// Offline check of the KQL files in the order and form the case setup deploy script
// sends them: Ingress_Setup_RawVelociraptorEvents.kql, mappings/**/*.kql,
// analysis/**/*.kql, each without whole-line comments and blank lines, one command per "." line.
//
// Every command is parsed and analysed with Microsoft's KQL parser (Microsoft.Azure.Kusto.Language)
// against the database state built by the commands before it, so a function that uses a table or
// function created later, an unknown column or function, a syntax error or an unknown command is
// reported. Update policies are checked as ADX does at deploy time: source table and query exist and
// the query output has the target table's columns (name and type, same order).
//
// Usage: dotnet run --project tools/kql_check -- [repo root] [--files a.kql b.kql ...]
// Without --files the committed files (git ls-files) are checked. Exit code 1 when an error is found.
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Kusto.Language;
using Kusto.Language.Symbols;

static class KqlCheck
{
    const string Ingress = "Ingress_Setup_RawVelociraptorEvents.kql";
    static readonly Dictionary<string, Symbol> Members = new(StringComparer.Ordinal);
    static GlobalState globals = Rebuild();
    static int errors;
    static readonly List<string> messages = new();

    static GlobalState Rebuild() =>
        GlobalState.Default.WithDatabase(new DatabaseSymbol("velo", Members.Values));

    static int Main(string[] args)
    {
        var selftest = args.Contains("--selftest");
        var root = args.Length > 0 && !args[0].StartsWith("--") ? Path.GetFullPath(args[0]) : Directory.GetCurrentDirectory();
        var files = DeployFiles(root, args.SkipWhile(a => a != "--files").Skip(1).ToList(), useGit: !selftest);
        var commands = 0;
        foreach (var file in files)
        {
            var rel = Path.GetRelativePath(root, file);
            foreach (var cmd in Statements(File.ReadAllText(file)))
            {
                commands++;
                Check(rel, cmd);
            }
        }
        Console.WriteLine($"kql_check: {files.Count} files, {commands} commands, {errors} error(s)");
        if (selftest)
            return SelfTest(files);
        return errors == 0 ? 0 : 1;
    }

    // --selftest: every "// EXPECT: <text>" line of the files must match one reported error, and every
    // reported error must be expected.
    static int SelfTest(List<string> files)
    {
        var expected = files.SelectMany(File.ReadAllLines)
            .Select(l => Regex.Match(l, @"^\s*//\s*EXPECT:\s*(.+?)\s*$")).Where(m => m.Success)
            .Select(m => m.Groups[1].Value).ToList();
        var missing = expected.Where(e => !messages.Any(m => m.Contains(e))).ToList();
        var unexpected = messages.Where(m => !expected.Any(m.Contains)).ToList();
        foreach (var e in missing) Console.WriteLine($"SELFTEST missing expected error: {e}");
        foreach (var m in unexpected) Console.WriteLine($"SELFTEST unexpected error: {m}");
        Console.WriteLine($"selftest: {expected.Count} expected, {missing.Count} missing, {unexpected.Count} unexpected");
        return missing.Count == 0 && unexpected.Count == 0 ? 0 : 1;
    }

    // ---------------------------------------------------------------- files and statements

    static List<string> DeployFiles(string root, List<string> explicitFiles, bool useGit)
    {
        if (explicitFiles.Count > 0)
            return explicitFiles.Select(Path.GetFullPath).ToList();
        var tracked = useGit ? GitFiles(root) : null;
        bool Keep(string rel) => tracked == null || tracked.Contains(rel.Replace('\\', '/'));
        var list = new List<string>();
        if (File.Exists(Path.Combine(root, Ingress))) list.Add(Path.Combine(root, Ingress));
        foreach (var sub in new[] { "mappings", "analysis" })
        {
            var dir = Path.Combine(root, sub);
            if (!Directory.Exists(dir)) continue;
            list.AddRange(Directory.EnumerateFiles(dir, "*.kql", SearchOption.AllDirectories)
                .Where(f => Keep(Path.GetRelativePath(root, f)))
                .OrderBy(f => f, StringComparer.Ordinal));   // find | sort in the C locale
        }
        return list;
    }

    static HashSet<string> GitFiles(string root)
    {
        try
        {
            var p = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo("git", "ls-files -z -- *.kql")
            { WorkingDirectory = root, RedirectStandardOutput = true, RedirectStandardError = true });
            var output = p.StandardOutput.ReadToEnd();
            p.WaitForExit();
            return p.ExitCode == 0 ? output.Split('\0', StringSplitOptions.RemoveEmptyEntries).ToHashSet() : null;
        }
        catch (System.ComponentModel.Win32Exception) { return null; }
    }

    // case setup script: grep -v '^\s*//' | grep -v '^\s*$'; a command starts on a line beginning with "."
    public static List<string> Statements(string text)
    {
        var result = new List<string>();
        var cur = new StringBuilder();
        foreach (var line in text.Replace("\r\n", "\n").Split('\n'))
        {
            var t = line.TrimStart();
            if (t.Length == 0 || t.StartsWith("//")) continue;
            if (t.StartsWith(".") && cur.Length > 0) { result.Add(cur.ToString().TrimEnd()); cur.Clear(); }
            cur.Append(line).Append('\n');
        }
        if (cur.Length > 0) result.Add(cur.ToString().TrimEnd());
        return result;
    }

    // ---------------------------------------------------------------- checks

    static void Error(string file, string cmd, string message)
    {
        errors++;
        messages.Add($"{file}: {message}");
        var head = Regex.Replace(cmd, @"\s+", " ");
        Console.WriteLine($"ERROR {file}: {head[..Math.Min(head.Length, 90)]}\n      {message}");
    }

    static void Check(string file, string cmd)
    {
        // skipvalidation="true": ADX does not analyse the body when the function is created; only syntax counts
        var skipValidation = Regex.IsMatch(WithClause(cmd), @"skipvalidation\s*=\s*""?true", RegexOptions.IgnoreCase);
        var code = skipValidation ? KustoCode.Parse(cmd, globals) : KustoCode.ParseAndAnalyze(cmd, globals);
        // A function with an open-schema table parameter (T:(*)) is bound by ADX at the call site; the parser
        // knows no columns of T there, so unknown-name (KS142) and the type errors that follow (KS107) are
        // not errors of the definition. Syntax errors and unknown functions/tables are still reported.
        var openSchema = Regex.IsMatch(cmd, @"^\.create-or-alter\s+function\b[^{]*:\s*\(\s*\*\s*\)", RegexOptions.Singleline);
        foreach (var d in code.GetDiagnostics().Where(d => d.Severity == "Error"
                     && !(openSchema && (d.Code == "KS142" || d.Code == "KS107"))))
            Error(file, cmd, $"{d.Code} {d.Message} (at '{Snippet(cmd, d.Start, d.Length)}')");
        if (!skipValidation && code.Kind == "Command" && !(code.ResultType is TableSymbol t && t.Columns.Count > 0))
            Error(file, cmd, "unknown or unsupported command");

        Match m;
        if ((m = Regex.Match(cmd, @"^\.create(-merge)?\s+table\s+(\[?'?[\w.]+'?\]?)\s*\(", RegexOptions.Singleline)).Success)
            CreateTable(file, cmd, Unquote(m.Groups[2].Value), m.Index + m.Length - 1, m.Groups[1].Success);
        else if ((m = Regex.Match(cmd, @"^\.create-or-alter\s+function\s+", RegexOptions.Singleline)).Success)
            CreateFunction(file, cmd, m.Length);
        else if ((m = Regex.Match(cmd, @"^\.alter\s+table\s+(\[?'?[\w.]+'?\]?)\s+policy\s+update\s+@'(.*)'\s*$", RegexOptions.Singleline)).Success)
            UpdatePolicy(file, cmd, Unquote(m.Groups[1].Value), m.Groups[2].Value.Replace("''", "'"));
    }

    static void CreateTable(string file, string cmd, string name, int open, bool merge)
    {
        var close = Matching(cmd, open);
        if (close < 0) { Error(file, cmd, "unbalanced column list"); return; }
        var schema = cmd.Substring(open, close - open + 1);
        TableSymbol table;
        try { table = new TableSymbol(name, schema); }
        catch (Exception e) { Error(file, cmd, "column list: " + e.Message); return; }
        if (Members.TryGetValue(name, out var old) && old is TableSymbol existing)
        {
            if (merge)
                table = new TableSymbol(name, existing.Columns.Concat(table.Columns.Where(c => existing.GetColumn(c.Name) == null)));
            else
            {
                // ADX keeps the existing table: a second definition with another schema is silently ignored
                if (Schema(existing) != Schema(table))
                    Error(file, cmd, $"table {name} already created with another schema: {Schema(existing)}");
                return;
            }
        }
        Members[name] = table;
        globals = Rebuild();
    }

    static void CreateFunction(string file, string cmd, int pos)
    {
        // optional "with (...)", then Name(params) { body }
        var rest = cmd[pos..];
        var offset = pos;
        var w = Regex.Match(rest, @"^with\s*\(");
        if (w.Success)
        {
            var close = Matching(cmd, offset + w.Length - 1);
            if (close < 0) { Error(file, cmd, "unbalanced with (...)"); return; }
            offset = close + 1;
        }
        var n = Regex.Match(cmd[offset..], @"^\s*(\[?'?[\w.]+'?\]?)\s*\(");
        if (!n.Success) { Error(file, cmd, "function name not found"); return; }
        var name = Unquote(n.Groups[1].Value);
        var pOpen = offset + n.Length - 1;
        var pClose = Matching(cmd, pOpen);
        var bOpen = pClose < 0 ? -1 : cmd.IndexOf('{', pClose);
        var bClose = bOpen < 0 ? -1 : Matching(cmd, bOpen);
        if (bClose < 0) { Error(file, cmd, "function parameters or body not found"); return; }
        try
        {
            Members[name] = new FunctionSymbol(name, cmd.Substring(pOpen, pClose - pOpen + 1), cmd.Substring(bOpen, bClose - bOpen + 1));
            globals = Rebuild();
        }
        catch (Exception e) { Error(file, cmd, "function: " + e.Message); }
    }

    static void UpdatePolicy(string file, string cmd, string tableName, string json)
    {
        if (!Members.TryGetValue(tableName, out var t) || t is not TableSymbol target)
        { Error(file, cmd, $"update policy on unknown table {tableName}"); return; }
        JsonElement policies;
        try { policies = JsonDocument.Parse(json).RootElement; }
        catch (JsonException e) { Error(file, cmd, "policy JSON: " + e.Message); return; }
        foreach (var p in policies.EnumerateArray())
        {
            var source = p.TryGetProperty("Source", out var s) ? s.GetString() : null;
            var query = p.TryGetProperty("Query", out var q) ? q.GetString() : null;
            if (source == null || !(Members.TryGetValue(source, out var st) && st is TableSymbol))
                Error(file, cmd, $"update policy source table {source} does not exist");
            if (string.IsNullOrWhiteSpace(query)) { Error(file, cmd, "update policy without Query"); continue; }
            var code = KustoCode.ParseAndAnalyze(query, globals);
            var diags = code.GetDiagnostics().Where(d => d.Severity == "Error").ToList();
            foreach (var d in diags)
                Error(file, cmd, $"update policy query {query}: {d.Code} {d.Message}");
            if (diags.Count > 0) continue;
            if (code.ResultType is not TableSymbol result)
            { Error(file, cmd, $"update policy query {query} does not return a table"); continue; }
            if (Schema(result) != Schema(target))
                Error(file, cmd, $"update policy query {query} returns ({Schema(result)})\n      table {tableName} has  ({Schema(target)})");
        }
    }

    // ---------------------------------------------------------------- helpers

    // the "with (...)" properties of a .create-or-alter function command ("" when there are none)
    static string WithClause(string cmd)
    {
        var m = Regex.Match(cmd, @"^\.create-or-alter\s+function\s+with\s*\(", RegexOptions.Singleline);
        if (!m.Success) return "";
        var close = Matching(cmd, m.Length - 1);
        return close < 0 ? "" : cmd.Substring(m.Length, close - m.Length);
    }

    static string Schema(TableSymbol t) => string.Join(", ", t.Columns.Select(c => $"{c.Name}:{c.Type.Name}"));

    static string Unquote(string name) => name.Trim('[', ']', '\'', '"');

    static string Snippet(string s, int start, int length)
    {
        start = Math.Clamp(start, 0, s.Length);
        return s.Substring(start, Math.Clamp(Math.Max(length, 1), 0, Math.Min(60, s.Length - start))).Replace('\n', ' ');
    }

    // index of the bracket that closes the one at `open`; skips string literals; -1 when unbalanced
    public static int Matching(string s, int open)
    {
        var depth = 0;
        for (var i = open; i < s.Length; i++)
        {
            var c = s[i];
            if (c == '"' || c == '\'')
            {
                var verbatim = i > 0 && s[i - 1] == '@';
                for (i++; i < s.Length; i++)
                {
                    if (!verbatim && s[i] == '\\') { i++; continue; }
                    if (s[i] == c)
                    {
                        if (verbatim && i + 1 < s.Length && s[i + 1] == c) { i++; continue; }
                        break;
                    }
                }
                continue;
            }
            if (c == '(' || c == '{' || c == '[') depth++;
            else if (c == ')' || c == '}' || c == ']')
            {
                depth--;
                if (depth == 0) return i;
            }
        }
        return -1;
    }
}
