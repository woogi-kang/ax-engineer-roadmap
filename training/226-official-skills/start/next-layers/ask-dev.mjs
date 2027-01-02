const name = process.argv[2] ?? "get_compilation_issues";
const port = process.env.PORT ?? 3000;

const res = await fetch(`http://localhost:${port}/_next/mcp`, {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
  },
  body: JSON.stringify({
    jsonrpc: "2.0",
    id: 1,
    method: "tools/call",
    params: { name, arguments: {} },
  }),
});
const text = await res.text();
const line = text.split("\n").find((l) => l.startsWith("data: "));
const answer = JSON.parse(JSON.parse(line.slice(6)).result.content[0].text);

if (answer.issues) {
  console.log(`문제 ${answer.issues.length}개`);
  for (const { filePath, title, source } of answer.issues) {
    const row = source ? `:${source.range.start.line}` : "";
    console.log(`- ${filePath}${row} ${title.split("\n")[0]}`);
  }
} else {
  console.log(JSON.stringify(answer, null, 2));
}
