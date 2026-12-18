// Reads a JSON array of TeX strings on stdin, writes a JSON array of KaTeX HTML strings.
const katex = require(require('path').join(__dirname, 'node_modules', 'katex'));
let buf = '';
process.stdin.on('data', (d) => (buf += d));
process.stdin.on('end', () => {
  const items = JSON.parse(buf);
  const out = items.map((tex) => {
    try {
      return katex.renderToString(tex, { output: 'html', throwOnError: true, strict: 'ignore', trust: false });
    } catch (e) {
      return 'KATEX_ERROR: ' + e.message;
    }
  });
  process.stdout.write(JSON.stringify(out));
});
