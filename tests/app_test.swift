// Drives the Mac app from inside. tests/mac_app.py compiles it into a copy of the app that is only for testing.
import Cocoa
import WebKit

@MainActor func test(_ m: Main) async {
    let folder = URL(fileURLWithPath: ProcessInfo.processInfo.environment["SWEI_TEST_OUT"]!)
    let began = Date()
    var log: [String] = [], outside: [String] = []
    m.openOutside = { outside.append($0.absoluteString) }

    func js(_ code: String) async -> Any? { try? await m.web.callAsyncJavaScript(code, arguments: [:], in: nil, contentWorld: .page) }
    func note(_ line: String) {
        log.append(line + (line.hasPrefix("ok") ? "  [\(Int(Date().timeIntervalSince(began))) s]" : ""))
        try? log.joined(separator: "\n").write(to: folder.appendingPathComponent("log.txt"), atomically: true, encoding: .utf8)
    }
    func shot(_ name: String) async {
        guard let image = try? await m.web.takeSnapshot(configuration: nil), let tiff = image.tiffRepresentation else { return }
        try? NSBitmapImageRep(data: tiff)?.representation(using: .png, properties: [:])?.write(to: folder.appendingPathComponent(name + ".png"))
    }
    func wait(_ what: String, _ condition: String, seconds: Double = 30, needed: Bool = false) async {
        let end = Date().addingTimeInterval(seconds)
        while Date() < end {
            if await js("return !!(\(condition))") as? Bool == true { return note("ok   " + what) }
            try? await Task.sleep(nanoseconds: 100_000_000)
        }
        note("FAIL \(what): \(await js("return document.body.innerText") ?? "no page")")
        await shot("failed-\(log.count)")
        if needed { exit(1) }
    }
    func press(_ text: String, _ code: UInt16, _ flags: NSEvent.ModifierFlags = []) {
        for kind in [NSEvent.EventType.keyDown, .keyUp] {
            m.window.sendEvent(NSEvent.keyEvent(
                with: kind, location: .zero, modifierFlags: flags, timestamp: ProcessInfo.processInfo.systemUptime,
                windowNumber: m.window.windowNumber, context: nil, characters: text, charactersIgnoringModifiers: text, isARepeat: false, keyCode: code)!)
        }
    }
    func choose(_ what: Selector) {
        if !NSApp.sendAction(what, to: nil, from: nil) {
            note("no window took \(what): active \(NSApp.isActive), key \(m.window.isKeyWindow), first \(String(describing: m.window.firstResponder))")
            NSApp.sendAction(what, to: m.web, from: nil)
        }
    }
    func paste(_ text: String) async {
        _ = await js("document.querySelector('.cm-content').focus()")
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        choose(#selector(NSText.paste(_:)))
    }
    func click(_ name: String) async {
        _ = await js("[...document.querySelectorAll('button')].find(b => b.textContent.trim().startsWith('\(name)') && b.checkVisibility()).click()")
    }
    let code = "[...document.querySelectorAll('.cm-line')].map(x => x.textContent).join('\\n')"

    await wait("the page opens", "document.querySelector('h1')?.textContent.includes('What are you practising')", seconds: 170, needed: true)
    await wait("the agent on the user's PATH is found", "document.querySelector('#agent')?.selectedOptions[0].textContent === 'Claude Code'")
    await shot("app-start")
    await click("Python")
    await click("Start 45-minute")
    await wait("an interview starts", "document.querySelector('.clock') && document.querySelector('.cm-content')", needed: true)
    _ = await js("document.querySelector('[aria-label=\"Message to the interviewer\"]').focus()")
    m.window.makeFirstResponder(m.web)
    press("h", 4); press("i", 34); press("\r", 36)
    await wait("the agent answers", "document.body.innerText.includes('What will you keep?')")

    _ = await js("document.querySelector('.cm-content').focus()")
    m.window.makeFirstResponder(m.web)
    for _ in 0..<100 where !m.window.isKeyWindow {  // tests/mac_app.py brings the app to the front
        try? await Task.sleep(nanoseconds: 200_000_000)
    }
    note("active \(NSApp.isActive), key \(m.window.isKeyWindow)")
    choose(#selector(NSText.selectAll(_:)))
    await wait("the menu's Select All works", "getSelection().toString().includes('class') && getSelection().toString().includes('pass')")
    try? await Task.sleep(nanoseconds: 300_000_000)  // the editor notices a moment later
    for (text, key, flags) in [
        ("x", 7, []), (" ", 49, []), ("=", 24, []), (" ", 49, []), ("\"", 39, .shift), ("a", 0, []), ("\"", 39, .shift), (" ", 49, []), (" ", 49, []),
        ("-", 27, []), ("-", 27, []), ("b", 11, []), (" ", 49, []),
    ] as [(String, UInt16, NSEvent.ModifierFlags)] { press(text, key, flags) }
    try? await Task.sleep(nanoseconds: 1_000_000_000)
    note("typed: \(await js("return \(code)") ?? "")")
    await wait("typed code is left as it is", "/^x = \"a\"+  --b $/.test(\(code))")

    NSPasteboard.general.clearContents()
    NSPasteboard.general.setString("# pasted", forType: .string)
    choose(#selector(NSText.paste(_:)))
    await wait("the menu's Paste works", "\(code).includes('# pasted')")
    await click("Run tests")
    await wait("code runs", "document.querySelector('.out .score.bad') || document.querySelector('.out')?.textContent.includes('Error')")
    await shot("app-live")

    _ = await js("""
        const a = document.createElement("a"); a.href = "https://example.com/x"; a.target = "_blank"; a.id = "far"; a.textContent = "far";
        a.style = "position:fixed;left:0;bottom:0;width:80px;height:40px;z-index:99;background:#fff"; document.body.append(a);
        """)
    try? await Task.sleep(nanoseconds: 500_000_000)
    for kind in [NSEvent.EventType.leftMouseDown, .leftMouseUp] {
        m.window.sendEvent(NSEvent.mouseEvent(
            with: kind, location: NSPoint(x: 20, y: 20), modifierFlags: [], timestamp: ProcessInfo.processInfo.systemUptime,
            windowNumber: m.window.windowNumber, context: nil, eventNumber: 1, clickCount: 1, pressure: 1)!)
    }
    try? await Task.sleep(nanoseconds: 1_000_000_000)
    note((outside == ["https://example.com/x"] ? "ok   " : "FAIL ") + "links open in the browser: \(outside)")

    let port = m.page!.port!, key = m.page!.fragment!
    _ = await js("await fetch('/api/quit', {method: 'POST', headers: {'X-Swei-Key': sessionStorage.getItem('swei'), 'Content-Type': 'application/json'}, body: '{}'})")
    try? await Task.sleep(nanoseconds: 7_000_000_000)
    await paste("# while it was away ")
    await wait("typing goes on without the server", "\(code).includes('# while it was away')")
    m.applicationDidBecomeActive(Notification(name: NSApplication.didBecomeActiveNotification))
    await wait("a stopped server is started again, and the interview goes on with the unsaved text",
               "location.hash !== '#\(key)' && location.port === '\(port)' && document.querySelector('.clock') && \(code).includes('# while it was away')")
    await wait("that text is saved", "document.querySelector('.tab .mut')?.textContent === 'Saved'")

    await paste("# the last words " + String(repeating: "x", count: 70_000))  // more than a page may send while it closes
    await wait("the last words are typed", "\(code).includes('# the last words')")
    note("done")
    m.window.performClose(nil)  // at once, before the page saves by itself
}
