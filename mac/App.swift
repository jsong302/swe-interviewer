// The Mac app: a window around the page that `run.py start` serves. `python3 install.py --app` builds it.
import Cocoa
import WebKit

let folder = Bundle.main.object(forInfoDictionaryKey: "SweiFolder") as? String ?? ""
let myEnvironment = ProcessInfo.processInfo.environment

/// Runs a program to its end. nil means that it did not start or took too long.
func run(_ path: String, _ arguments: [String], _ environment: [String: String], seconds: Double) -> (code: Int32, out: String)? {
    // A file and not a pipe: something the program leaves running would keep a pipe open.
    let file = FileManager.default.temporaryDirectory.appendingPathComponent("swei-\(UUID().uuidString)")
    FileManager.default.createFile(atPath: file.path, contents: nil, attributes: [.posixPermissions: 0o600])
    defer { try? FileManager.default.removeItem(at: file) }
    guard let out = try? FileHandle(forWritingTo: file) else { return nil }
    let p = Process(), ended = DispatchSemaphore(value: 0)
    p.executableURL = URL(fileURLWithPath: path)
    p.arguments = arguments
    p.environment = environment
    p.standardInput = FileHandle.nullDevice
    p.standardOutput = out
    p.standardError = out
    p.terminationHandler = { _ in ended.signal() }
    guard (try? p.run()) != nil else { return nil }
    guard ended.wait(timeout: .now() + seconds) == .success else {
        kill(p.processIdentifier, SIGKILL)
        return nil
    }
    return (p.terminationStatus, (try? Data(contentsOf: file)).map { String(decoding: $0, as: UTF8.self) } ?? "")
}

/// What a new terminal window would have. An app opened from the Dock does not get the user's PATH.
func terminalEnvironment() -> [String: String] {
    let file = FileManager.default.temporaryDirectory.appendingPathComponent("swei-\(UUID().uuidString)")
    defer { try? FileManager.default.removeItem(at: file) }
    var shell = myEnvironment["SHELL"] ?? "/bin/zsh"
    if !["zsh", "bash", "fish"].contains((shell as NSString).lastPathComponent) { shell = "/bin/zsh" }
    var mine = myEnvironment
    mine["SWEI_APP"] = Bundle.main.executablePath
    mine["SWEI_ENVIRONMENT"] = file.path
    // The shell reads the user's settings, then becomes this program, which writes down what it was given.
    _ = run(shell, ["-l", "-i", "-c", "exec \"$SWEI_APP\" --environment"], mine, seconds: 20)
    var found = (try? Data(contentsOf: file)).flatMap { try? JSONDecoder().decode([String: String].self, from: $0) } ?? [:]
    if found.isEmpty { found = myEnvironment }
    // Some settings only count in a real terminal, so the usual places are always there, after the user's own.
    var places = (found["PATH"] ?? "").split(separator: ":").map(String.init)
    let system = ["/usr/bin", "/bin", "/usr/sbin", "/sbin"]
    if places.allSatisfy(system.contains) { places = [] }  // nothing of the user's own
    for place in ["\(NSHomeDirectory())/.local/bin", "/opt/homebrew/bin", "/usr/local/bin"] + system where !places.contains(place) { places.append(place) }
    found["PATH"] = places.joined(separator: ":")
    found["SWEI_APP"] = nil
    found["SWEI_ENVIRONMENT"] = nil
    return found
}

if CommandLine.arguments.contains("--environment"), let file = myEnvironment["SWEI_ENVIRONMENT"] {
    FileManager.default.createFile(atPath: file, contents: try? JSONEncoder().encode(myEnvironment), attributes: [.posixPermissions: 0o600])
    exit(0)
}

final class Main: NSObject, NSApplicationDelegate, NSWindowDelegate, WKNavigationDelegate, WKUIDelegate {
    var window: NSWindow!
    var web: WKWebView!
    var page: URL?  // the page's address, once it is known
    var starting = false
    var leaving = false
    var openOutside: (URL) -> Void = { NSWorkspace.shared.open($0) }

    func applicationWillFinishLaunching(_ note: Notification) {
        // Code needs the characters that were typed, so none of the corrections that macOS makes in text.
        for name in ["QuoteSubstitution", "DashSubstitution", "TextReplacement", "SpellingCorrection"] {
            UserDefaults.standard.set(false, forKey: "WebAutomatic\(name)Enabled")
            UserDefaults.standard.set(false, forKey: "NSAutomatic\(name)Enabled")
        }
        for name in ["PeriodSubstitution", "Capitalization"] { UserDefaults.standard.set(false, forKey: "NSAutomatic\(name)Enabled") }
        NSWindow.allowsAutomaticWindowTabbing = false
        NSApp.mainMenu = menu()

        let settings = WKWebViewConfiguration()
        settings.preferences.tabFocusesLinks = true  // as in other browsers, Tab reaches every button
        web = WKWebView(frame: .zero, configuration: settings)
        web.navigationDelegate = self
        web.uiDelegate = self
        window = NSWindow(
            contentRect: NSRect(x: 0, y: 0, width: 1440, height: 900), styleMask: [.titled, .closable, .miniaturizable, .resizable],
            backing: .buffered, defer: false)
        window.title = "SWE Interviewer"
        window.isReleasedWhenClosed = false
        window.delegate = self
        window.contentMinSize = NSSize(width: 390, height: 480)
        window.contentView = web
        window.center()
        window.setFrameAutosaveName("main")
        let built = Bundle.main.url(forResource: "App", withExtension: "swift").flatMap { try? Data(contentsOf: $0) }
        let current = try? Data(contentsOf: URL(fileURLWithPath: folder + "/mac/App.swift"))
        if let current, built != current { window.subtitle = "To update this app, run python3 install.py again" }
    }

    func applicationDidFinishLaunching(_ note: Notification) {
        web.loadHTMLString("<meta name='color-scheme' content='light dark'><body style='font: 16px -apple-system; color: gray; padding: 40px'>Opening…", baseURL: nil)
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        open()
        // The server stops by itself some hours after the last sign of a page, for example while the Mac was asleep.
        Timer.scheduledTimer(withTimeInterval: 20, repeats: true) { _ in self.check() }
        NSWorkspace.shared.notificationCenter.addObserver(forName: NSWorkspace.didWakeNotification, object: nil, queue: .main) { _ in self.check() }
    }

    /// Starts the server if it is not running, and shows its page.
    @objc func open() {
        if starting || leaving { return }
        starting = true
        let port = page?.port
        DispatchQueue.global(qos: .userInitiated).async {
            let environment = terminalEnvironment()
            func start(_ more: [String]) -> (address: URL?, said: String) {
                let done = run("/usr/bin/env", ["python3", folder + "/run.py", "start", "--no-open"] + more, environment, seconds: 150)
                let said = done?.out ?? "It took too long to start."
                return (said.range(of: #"http://127\.0\.0\.1:\d+/#\S+"#, options: .regularExpression).flatMap { URL(string: String(said[$0])) }, said)
            }
            // At the same port the page still has what it had not saved yet.
            var got = port.map { start(["--port", String($0)]) } ?? start([])
            if got.address == nil, port != nil { got = start([]) }
            let (address, said) = got
            DispatchQueue.main.async {
                self.starting = false
                if let address { self.show(address) } else { self.failed(said) }
            }
        }
    }

    func show(_ address: URL) {
        // The same address again would only move within the page.
        if page == address && web.url?.port == address.port { web.reload() } else { web.load(URLRequest(url: address)) }
        page = address
    }

    func failed(_ why: String) {
        let a = NSAlert()
        a.messageText = "The interview page could not be opened"
        a.informativeText = FileManager.default.fileExists(atPath: folder + "/run.py")
            ? String(why.trimmingCharacters(in: .whitespacesAndNewlines).suffix(900))
            : "The folder \(folder) is not there any more. If you moved it, run python3 install.py in its new place."
        a.addButton(withTitle: "Try again")
        a.addButton(withTitle: "Quit")
        if a.runModal() == .alertFirstButtonReturn { open() } else { page = nil; NSApp.terminate(nil) }
    }

    /// `run.py start` opens the app this way, for example with a question from the user's agent.
    func application(_ app: NSApplication, open urls: [URL]) {
        if page != nil { open() }
    }

    func applicationDidBecomeActive(_ note: Notification) { check() }

    /// Starts the server again if it has stopped. Asking also keeps it running for as long as the app is open.
    func check() {
        guard let page, let key = page.fragment, !starting, !leaving, let url = URL(string: "/api/ping", relativeTo: page) else { return }
        var ask = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 10)
        ask.setValue(key, forHTTPHeaderField: "X-Swei-Key")
        URLSession.shared.dataTask(with: ask) { _, answer, e in
            let gone = (e as? URLError)?.code == .cannotConnectToHost
            let other = (answer as? HTTPURLResponse).map { $0.statusCode != 200 } ?? false  // something else at this port
            if gone || other { DispatchQueue.main.async { if self.page == page { self.open() } } }
        }.resume()
    }

    func windowShouldClose(_ w: NSWindow) -> Bool {
        NSApp.terminate(nil)
        return false  // it closes with the app, once everything is saved
    }

    func applicationShouldTerminate(_ app: NSApplication) -> NSApplication.TerminateReply {
        if page == nil || leaving { return .terminateNow }
        leaving = true
        var answered = false
        func finish(_ saved: Bool) {
            if answered { return }
            answered = true
            if saved { return app.reply(toApplicationShouldTerminate: true) }
            let a = NSAlert()
            a.messageText = "The last thing you typed could not be saved"
            a.informativeText = "The program behind the page did not answer. Go back to start it again and keep your text."
            a.addButton(withTitle: "Go back")
            a.addButton(withTitle: "Quit anyway")
            let quit = a.runModal() == .alertSecondButtonReturn
            leaving = quit
            app.reply(toApplicationShouldTerminate: quit)
            if !quit { check() }
        }
        web.callAsyncJavaScript("return globalThis.closeAll ? await closeAll() : true", arguments: [:], in: nil, in: .page) { result in
            if case .success = result { finish(true) } else { finish(false) }
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 8) { finish(false) }
        return .terminateLater  // closeAll also stops the program behind the page, unless an interview or a review is running
    }

    // The page ----------------------------------------------------------------------------------

    func webView(_ w: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { return decisionHandler(.cancel) }
        if url.scheme == "about" || url.host == "127.0.0.1" && url.port == page?.port { return decisionHandler(.allow) }
        if action.navigationType == .linkActivated, ["http", "https"].contains(url.scheme) { openOutside(url) }
        decisionHandler(.cancel)
    }

    func webView(_ w: WKWebView, didFinish navigation: WKNavigation!) {
        window.makeFirstResponder(web)
    }

    func webView(_ w: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError e: Error) {
        if (e as? URLError)?.code == .cannotConnectToHost { open() }
    }

    func webViewWebContentProcessDidTerminate(_ w: WKWebView) {
        if !leaving { w.reload() }
    }

    // The menus ---------------------------------------------------------------------------------

    @objc func larger() { web.pageZoom = min(web.pageZoom * 1.1, 3) }
    @objc func smaller() { web.pageZoom = max(web.pageZoom / 1.1, 0.5) }
    @objc func actualSize() { web.pageZoom = 1 }

    func menu() -> NSMenu {
        let bar = NSMenu()
        func add(_ title: String, _ items: [(String, Selector, String)?]) -> NSMenu {
            let m = NSMenu(title: title)
            for item in items {
                guard let (name, what, key) = item else { m.addItem(.separator()); continue }
                m.addItem(withTitle: name, action: what, keyEquivalent: key)
            }
            bar.addItem(withTitle: title, action: nil, keyEquivalent: "").submenu = m
            return m
        }
        let app = add("SWE Interviewer", [
            ("About SWE Interviewer", #selector(NSApplication.orderFrontStandardAboutPanel(_:)), ""), nil,
            ("Hide SWE Interviewer", #selector(NSApplication.hide(_:)), "h"),
            ("Hide Others", #selector(NSApplication.hideOtherApplications(_:)), "h"), nil,
            ("Quit SWE Interviewer", #selector(NSApplication.terminate(_:)), "q"),
        ])
        app.item(withTitle: "Hide Others")?.keyEquivalentModifierMask = [.command, .option]
        _ = add("Edit", [
            ("Undo", Selector(("undo:")), "z"), ("Redo", Selector(("redo:")), "Z"), nil,
            ("Cut", #selector(NSText.cut(_:)), "x"), ("Copy", #selector(NSText.copy(_:)), "c"),
            ("Paste", #selector(NSText.paste(_:)), "v"), ("Select All", #selector(NSText.selectAll(_:)), "a"),
        ])
        let view = add("View", [
            ("Reload", #selector(open), "r"), nil,
            ("Actual Size", #selector(actualSize), "0"), ("Zoom In", #selector(larger), "+"), ("Zoom Out", #selector(smaller), "-"), nil,
            ("Enter Full Screen", #selector(NSWindow.toggleFullScreen(_:)), "f"),
        ])
        view.item(withTitle: "Enter Full Screen")?.keyEquivalentModifierMask = [.command, .control]
        NSApp.windowsMenu = add("Window", [
            ("Minimize", #selector(NSWindow.performMiniaturize(_:)), "m"), ("Close", #selector(NSWindow.performClose(_:)), "w"),
        ])
        return bar
    }
}

let app = NSApplication.shared
let main = Main()
app.delegate = main
app.setActivationPolicy(.regular)
#if TESTING
Task { @MainActor in await test(main) }
#endif
app.run()
