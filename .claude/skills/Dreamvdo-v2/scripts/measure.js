// วัดความกว้างข้อความด้วย AppKit · usage: osascript -l JavaScript measure.js <font> <size> <text>...  → ความกว้าง (px) ทีละบรรทัด
ObjC.import('AppKit');
function run(argv) { const f = $.NSFont.fontWithNameSize(argv[0], Number(argv[1]));
  const a = $.NSDictionary.dictionaryWithObjectForKey(f, $.NSFontAttributeName);
  return argv.slice(2).map(t => $(t).sizeWithAttributes(a).width.toFixed(1)).join('\n'); }
