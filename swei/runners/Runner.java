import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** Runs one Java solution against cases: java Runner job.json results.jsonl. No libraries. */
public class Runner {
    static final class Json {
        final String s; int i;
        Json(String s) { this.s = s; }
        void ws() { while (i < s.length() && s.charAt(i) <= ' ') i++; }
        Object value() {
            ws(); char c = s.charAt(i);
            if (c == '{') {
                Map<String, Object> m = new LinkedHashMap<>(); i++; ws();
                if (s.charAt(i) == '}') { i++; return m; }
                while (true) { ws(); String k = string(); ws(); i++; m.put(k, value()); ws(); if (s.charAt(i++) == '}') return m; }
            }
            if (c == '[') {
                List<Object> a = new ArrayList<>(); i++; ws();
                if (s.charAt(i) == ']') { i++; return a; }
                while (true) { a.add(value()); ws(); if (s.charAt(i++) == ']') return a; }
            }
            if (c == '"') return string();
            if (c == 't') { i += 4; return true; }
            if (c == 'f') { i += 5; return false; }
            if (c == 'n') { i += 4; return null; }
            int j = i; while (i < s.length() && "+-0123456789.eE".indexOf(s.charAt(i)) >= 0) i++;
            String n = s.substring(j, i);
            if (n.indexOf('.') < 0 && n.indexOf('e') < 0 && n.indexOf('E') < 0) return Long.parseLong(n);
            return Double.parseDouble(n);
        }
        String string() {
            StringBuilder b = new StringBuilder(); i++;
            while (true) {
                char c = s.charAt(i++);
                if (c == '"') return b.toString();
                if (c != '\\') { b.append(c); continue; }
                c = s.charAt(i++);
                switch (c) {
                    case 'n': b.append('\n'); break; case 't': b.append('\t'); break; case 'r': b.append('\r'); break;
                    case 'b': b.append('\b'); break; case 'f': b.append('\f'); break;
                    case 'u': b.append((char) Integer.parseInt(s.substring(i, i + 4), 16)); i += 4; break;
                    default: b.append(c);
                }
            }
        }
    }

    static void write(Object o, StringBuilder b) {
        if (o == null) b.append("null");
        else if (o instanceof Double || o instanceof Float) {
            double d = ((Number) o).doubleValue();
            if (Double.isNaN(d)) b.append("\"nan\""); else if (Double.isInfinite(d)) b.append(d > 0 ? "\"inf\"" : "\"-inf\""); else b.append(d);
        } else if (o instanceof Number || o instanceof Boolean) b.append(o);
        else if (o instanceof Optional) write(((Optional<?>) o).orElse(null), b);
        else if (o instanceof Map) {
            b.append('{'); boolean first = true;
            for (Map.Entry<?, ?> e : ((Map<?, ?>) o).entrySet()) { if (!first) b.append(','); first = false; write(String.valueOf(e.getKey()), b); b.append(':'); write(e.getValue(), b); }
            b.append('}');
        } else if (o instanceof Iterable) {
            b.append('['); boolean first = true;
            for (Object x : (Iterable<?>) o) { if (!first) b.append(','); first = false; write(x, b); }
            b.append(']');
        } else if (o.getClass().isArray()) {
            b.append('['); for (int k = 0; k < Array.getLength(o); k++) { if (k > 0) b.append(','); write(Array.get(o, k), b); } b.append(']');
        } else {
            b.append('"');
            for (char c : o.toString().toCharArray()) { if (c == '"' || c == '\\') b.append('\\').append(c); else if (c < 32) b.append(String.format("\\u%04x", (int) c)); else b.append(c); }
            b.append('"');
        }
    }

    static Object convert(Object v, Type t) {
        if (t instanceof WildcardType) t = ((WildcardType) t).getUpperBounds()[0];
        if (t instanceof ParameterizedType) {
            ParameterizedType p = (ParameterizedType) t; Class<?> raw = (Class<?>) p.getRawType(); Type[] a = p.getActualTypeArguments();
            if (v == null) return null;
            if (Map.class.isAssignableFrom(raw)) { Map<Object, Object> m = new LinkedHashMap<>(); for (Map.Entry<?, ?> e : ((Map<?, ?>) v).entrySet()) m.put(key((String) e.getKey(), a[0]), convert(e.getValue(), a[1])); return m; }
            Collection<Object> c = Set.class.isAssignableFrom(raw) ? new LinkedHashSet<>() : new ArrayList<>();
            for (Object x : (List<?>) v) c.add(convert(x, a[0]));
            return c;
        }
        Class<?> c = t instanceof Class ? (Class<?>) t : Object.class;
        if (v == null) return null;
        if (c.isArray()) { List<?> l = (List<?>) v; Object arr = Array.newInstance(c.getComponentType(), l.size()); for (int k = 0; k < l.size(); k++) Array.set(arr, k, convert(l.get(k), c.getComponentType())); return arr; }
        if (c == int.class || c == Integer.class) return Math.toIntExact(((Number) v).longValue());
        if (c == long.class || c == Long.class) return ((Number) v).longValue();
        if (c == double.class || c == Double.class) return ((Number) v).doubleValue();
        if (c == char.class || c == Character.class) return ((String) v).charAt(0);
        return v;
    }
    static Object key(String k, Type t) { return t == Integer.class ? (Object) Integer.valueOf(k) : t == Long.class ? (Object) Long.valueOf(k) : k; }

    static Object[] args(List<?> raw, Type[] types) { Object[] out = new Object[types.length]; for (int k = 0; k < types.length; k++) out[k] = convert(raw.get(k), types[k]); return out; }

    static Method method(Class<?> c, String name, int n) {
        for (Method m : c.getDeclaredMethods()) if (m.getName().equals(name) && m.getParameterCount() == n && !m.isSynthetic()) { m.setAccessible(true); return m; }
        throw new IllegalArgumentException("Your class must define " + name + " with " + n + " parameter" + (n == 1 ? "" : "s") + ".");
    }

    static String describe(Throwable e) {
        while (e instanceof InvocationTargetException && e.getCause() != null) e = e.getCause();
        String where = "";
        for (StackTraceElement f : e.getStackTrace()) {
            String n = f.getFileName();
            // Everything beside this runner is the candidate's.
            if (n == null || n.equals("Runner.java") || f.getModuleName() != null) continue;
            where = " (" + (n.equals(file) ? "" : n + ", ") + "line " + f.getLineNumber() + ")"; break;
        }
        return e.getClass().getSimpleName() + ": " + e.getMessage() + where;
    }
    static String file = "";

    @SuppressWarnings("unchecked")
    public static void main(String[] a) throws Exception {
        Map<String, Object> job = (Map<String, Object>) new Json(Files.readString(Path.of(a[0]))).value();
        String entry = (String) job.get("java_class"), fn = (String) job.get("java_method");
        file = entry + ".java";
        PrintStream real = System.out;
        try (Writer out = Files.newBufferedWriter(Path.of(a[1]), StandardCharsets.UTF_8)) {
            Class<?> c;
            try { c = Class.forName(entry); }
            catch (Throwable e) { StringBuilder b = new StringBuilder("{\"fatal\":"); write("Your file must define class " + entry + ".", b); out.write(b + "}\n"); return; }
            for (Object o : (List<?>) job.get("cases")) {
                Map<String, Object> k = (Map<String, Object>) o;
                ByteArrayOutputStream buf = new Printed(); System.setOut(new PrintStream(buf, true, "UTF-8"));
                StringBuilder b = new StringBuilder("{"); long t0 = 0, t1;
                try {
                    Object got;
                    if (k.containsKey("args")) {
                        List<?> raw = (List<?>) k.get("args"); Method m = method(c, fn, raw.size());
                        Object self = Modifier.isStatic(m.getModifiers()) ? null : maker(c, 0).newInstance();
                        Object[] av = args(raw, m.getGenericParameterTypes()); t0 = System.nanoTime(); got = m.invoke(self, av); t1 = System.nanoTime();
                    } else {
                        Constructor<?> made = maker(c, ((List<?>) k.get("init")).size()); Object[] with = args((List<?>) k.get("init"), made.getGenericParameterTypes());
                        t0 = System.nanoTime(); Object self = made.newInstance(with); long spent = System.nanoTime() - t0; List<Object> res = new ArrayList<>(); List<?> calls = (List<?>) k.get("calls");
                        Method[] ms = new Method[calls.size()]; Object[][] as = new Object[calls.size()][]; Map<String, Method> seen = new HashMap<>();
                        for (int q = 0; q < ms.length; q++) { List<?> call = (List<?>) calls.get(q); List<?> raw = (List<?>) call.get(1); String n = (String) call.get(0);
                            Method m = seen.get(n + raw.size()); if (m == null) { m = method(c, n, raw.size()); seen.put(n + raw.size(), m); } ms[q] = m; as[q] = args(raw, m.getGenericParameterTypes()); }
                        t0 = System.nanoTime() - spent; long ours = 0;
                        for (int q = 0; q < ms.length; q++) { Object r = ms[q].invoke(self, as[q]); if (r == null || r instanceof Number || r instanceof Boolean || r instanceof String) { res.add(r); continue; }
                            long s = System.nanoTime(); res.add(copy(r)); ours += System.nanoTime() - s; }
                        t1 = System.nanoTime() - ours; got = res;
                    }
                    b.append("\"got\":"); write(got, b); b.append(",\"ms\":").append((t1 - t0) / 1e6);
                } catch (Throwable e) { b.append("\"error\":"); write(describe(e), b); b.append(",\"ms\":").append(t0 == 0 ? 0 : (System.nanoTime() - t0) / 1e6); }
                finally { System.setOut(real); }
                String so = buf.toString("UTF-8"); b.append(",\"stdout\":"); write(so.length() > 2000 ? so.substring(0, 2000) : so, b);
                out.write(b.append("}\n").toString()); out.flush();
            }
        }
    }
    /** What a call returns must be recorded as it was then, even if the solution changes it later. */
    static Object copy(Object o) {
        if (o instanceof Map) { Map<Object, Object> m = new LinkedHashMap<>(); for (Map.Entry<?, ?> e : ((Map<?, ?>) o).entrySet()) m.put(e.getKey(), copy(e.getValue())); return m; }
        if (o instanceof Collection) { List<Object> l = new ArrayList<>(); for (Object x : (Collection<?>) o) l.add(copy(x)); return o instanceof Set ? new LinkedHashSet<>(l) : l; }
        if (o != null && o.getClass().isArray()) { int n = java.lang.reflect.Array.getLength(o); List<Object> l = new ArrayList<>(n); for (int i = 0; i < n; i++) l.add(copy(java.lang.reflect.Array.get(o, i))); return l; }
        return o;
    }
    /** Keeps the start of what a solution prints, however much that is. */
    static class Printed extends ByteArrayOutputStream {
        @Override public synchronized void write(int b) { if (count < 8000) super.write(b); }
        @Override public synchronized void write(byte[] b, int at, int n) { if (count < 8000) super.write(b, at, Math.min(n, 8000)); }
    }
    static Constructor<?> maker(Class<?> c, int n) {
        for (Constructor<?> k : c.getDeclaredConstructors()) if (k.getParameterCount() == n) { k.setAccessible(true); return k; }
        throw new IllegalArgumentException("Your class needs a constructor with " + n + " parameters.");
    }
}
