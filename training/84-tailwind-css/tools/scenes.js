// Every state of ~/my-cafe that the deck (84) shows. demo.js writes each one into the real Vite project,
// saves it with Prettier (the way VS Code does), and opens http://localhost:5173 in Chromium.
// Files not listed in a scene keep the "setup" state: vite.config.ts with tailwindcss(), index.css with one @import.
const CARD = 'mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md';
const card = (name, price, cls = CARD) => `      <div className="${cls}">
        <h2 className="text-2xl font-bold text-amber-900">${name}</h2>
        <p className="mt-2 text-lg text-amber-700">${price}</p>
      </div>`;
const app = (body, mainCls = 'min-h-screen bg-amber-50 p-10') => `function App() {
  return (
    <main className="${mainCls}">
${body}
    </main>
  );
}

export default App;
`;
const H1 = '      <h1 className="text-center text-4xl font-bold text-amber-900">우리 카페 메뉴</h1>';

module.exports = {
  CARD,
  scenes: [
    // why: the plain CSS way (60, 61) inside the React project: class names invented in App.tsx, rules in App.css
    { name: 'plaincss', files: {
      'src/index.css': '',
      'src/App.css': `.menu {
  background-color: #fffbeb;
  padding: 40px;
}

.menu-title {
  text-align: center;
  font-size: 36px;
  color: #7b3306;
}

.card {
  max-width: 384px;
  margin: 24px auto 0;
  padding: 24px;
  border: 1px solid #fee685;
  border-radius: 16px;
  background-color: white;
}

.card-name {
  font-size: 24px;
  color: #7b3306;
}

.card-price {
  margin-top: 8px;
  font-size: 18px;
  color: #bb4d00;
}
`,
      'src/App.tsx': `import "./App.css";

function App() {
  return (
    <main className="menu">
      <h1 className="menu-title">우리 카페 메뉴</h1>
      <div className="card">
        <h2 className="card-name">아메리카노</h2>
        <p className="card-price">4500원</p>
      </div>
    </main>
  );
}

export default App;
`,
      'vite.config.ts': 'TEMPLATE',
    } },
    // the same card, Tailwind
    { name: 'why2', files: { 'src/App.tsx': app([H1, card('아메리카노', '4500원')].join('\n')) } },
    // smallest example
    { name: 'first', files: { 'src/App.tsx': `function App() {
  return <h1 className="text-3xl font-bold text-amber-900">우리 카페</h1>;
}

export default App;
` } },
    // before the @import line: same App.tsx, no Tailwind CSS
    { name: 'noimport', files: { 'src/index.css': '', 'src/App.tsx': 'SAME:first' } },
    // Tailwind's reset: plain tags lose their default look
    { name: 'reset', files: { 'src/App.tsx': `function App() {
  return (
    <main>
      <h1>우리 카페</h1>
      <p>오늘의 메뉴</p>
      <ul>
        <li>아메리카노</li>
        <li>라떼</li>
      </ul>
    </main>
  );
}

export default App;
` } },
    { name: 'resetplain', files: { 'src/index.css': '', 'src/App.tsx': 'SAME:reset' } },
    // reading class names: spacing
    { name: 'spacing', files: { 'src/App.tsx': `function App() {
  return (
    <main className="p-6">
      <p className="bg-amber-200 p-2">p-2</p>
      <p className="mt-4 bg-amber-200 p-6">p-6</p>
      <p className="mt-4 bg-amber-200 px-10 py-2">px-10 py-2</p>
    </main>
  );
}

export default App;
` } },
    // colors
    { name: 'colors', files: { 'src/App.tsx': `function App() {
  return (
    <main className="p-6">
      <p className="bg-amber-50 p-2">bg-amber-50</p>
      <p className="bg-amber-100 p-2">bg-amber-100</p>
      <p className="bg-amber-200 p-2">bg-amber-200</p>
      <p className="bg-amber-300 p-2">bg-amber-300</p>
      <p className="bg-amber-400 p-2">bg-amber-400</p>
      <p className="bg-amber-500 p-2">bg-amber-500</p>
      <p className="bg-amber-600 p-2 text-white">bg-amber-600</p>
      <p className="bg-amber-700 p-2 text-white">bg-amber-700</p>
      <p className="bg-amber-800 p-2 text-white">bg-amber-800</p>
      <p className="bg-amber-900 p-2 text-white">bg-amber-900</p>
      <p className="bg-amber-950 p-2 text-white">bg-amber-950</p>
    </main>
  );
}

export default App;
` } },
    // text
    { name: 'text', files: { 'src/App.tsx': `function App() {
  return (
    <main className="p-6">
      <p className="text-sm">text-sm 라떼</p>
      <p className="text-base">text-base 라떼</p>
      <p className="text-xl">text-xl 라떼</p>
      <p className="text-3xl">text-3xl 라떼</p>
      <p className="text-3xl font-bold">font-bold 라떼</p>
      <p className="text-3xl font-bold text-amber-700">text-amber-700 라떼</p>
    </main>
  );
}

export default App;
` } },
    // box: border, rounded, shadow
    { name: 'box', files: { 'src/App.tsx': `function App() {
  return (
    <main className="bg-amber-50 p-6">
      <p className="bg-white p-4">bg-white p-4</p>
      <p className="mt-4 border border-amber-300 bg-white p-4">border</p>
      <p className="mt-4 rounded-2xl border border-amber-300 bg-white p-4">
        rounded-2xl
      </p>
      <p className="mt-4 rounded-2xl bg-white p-4 shadow-md">shadow-md</p>
    </main>
  );
}

export default App;
` } },
    // card build-up, step by step (real example 1)
    { name: 'card0', files: { 'src/App.tsx': app(`      <div>
        <h2>아메리카노</h2>
        <p>4500원</p>
      </div>`, 'p-10') } },
    { name: 'card1', files: { 'src/App.tsx': app(`      <div className="bg-white p-6">
        <h2>아메리카노</h2>
        <p>4500원</p>
      </div>`) } },
    { name: 'card2', files: { 'src/App.tsx': app(`      <div className="rounded-2xl border border-amber-200 bg-white p-6 shadow-md">
        <h2>아메리카노</h2>
        <p>4500원</p>
      </div>`) } },
    { name: 'card3', files: { 'src/App.tsx': app(`      <div className="rounded-2xl border border-amber-200 bg-white p-6 shadow-md">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg text-amber-700">4500원</p>
      </div>`) } },
    { name: 'card4', files: { 'src/App.tsx': app(card('아메리카노', '4500원')) } },
    // hover
    { name: 'hover', hover: 'div.rounded-2xl', files: { 'src/App.tsx': app(card('아메리카노', '4500원', CARD + ' hover:bg-amber-100')) } },
    // pitfalls
    { name: 'classattr', tsc: true, files: { 'src/App.tsx': `function App() {
  return <h1 class="text-3xl font-bold text-amber-900">우리 카페</h1>;
}

export default App;
` } },
    { name: 'typo', files: { 'src/App.tsx': `function App() {
  return <h1 className="text-3xl font-bold text-ambr-900">우리 카페</h1>;
}

export default App;
` } },
    { name: 'twice', files: { 'src/App.tsx': `function App() {
  return (
    <main className="p-6">
      <p className="bg-amber-200 p-10 p-2">p-10 p-2</p>
      <p className="mt-4 bg-amber-200 p-2 p-10">p-2 p-10</p>
    </main>
  );
}

export default App;
` } },
    { name: 'dynamic', files: { 'src/App.tsx': `const color = "red";

function App() {
  return (
    <main className="p-6">
      <p className={\`bg-\${color}-500 p-4 font-bold\`}>품절</p>
    </main>
  );
}

export default App;
` } },
    { name: 'dynamicfix', files: { 'src/App.tsx': `const badge = "bg-red-500";

function App() {
  return (
    <main className="p-6">
      <p className={\`\${badge} p-4 font-bold\`}>품절</p>
    </main>
  );
}

export default App;
` } },
    { name: 'noplugin', files: { 'vite.config.ts': 'TEMPLATE', 'src/App.tsx': 'SAME:first' } },
    // looking a name up: the price made bold
    { name: 'bold', files: { 'src/App.tsx': app(`      <div className="${CARD}">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg font-bold text-amber-700">4500원</p>
      </div>`) } },
    // what Tailwind Play shows for the same classes (HTML there, so class=; className here)
    { name: 'play', files: { 'src/App.tsx': `function App() {
  return (
    <main className="p-6">
      <div className="rounded-2xl bg-white p-6 shadow-md">아메리카노</div>
    </main>
  );
}

export default App;
` } },
    // real example 2: sold out card
    { name: 'soldout', files: { 'src/App.tsx': app([H1,
      card('라떼', '5000원'),
      `      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-gray-200 bg-gray-100 p-6">
        <span className="rounded-full bg-red-600 px-3 py-1 text-sm font-bold text-white">
          품절
        </span>
        <h2 className="mt-3 text-2xl font-bold text-gray-400 line-through">
          모카
        </h2>
        <p className="mt-2 text-lg text-gray-400">5500원</p>
      </div>`].join('\n')) } },
    // real example 3 (and the start of 85): the menu board, the card copied three times
    { name: 'final', hover: 'div.rounded-2xl >> nth=1', files: { 'src/App.tsx': app([H1,
      card('아메리카노', '4500원', CARD + ' hover:bg-amber-100'),
      card('라떼', '5000원', CARD + ' hover:bg-amber-100'),
      card('모카', '5500원', CARD + ' hover:bg-amber-100')].join('\n')) } },
  ],
};
