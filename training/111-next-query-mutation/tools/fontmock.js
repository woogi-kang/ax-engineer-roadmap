// Google Fonts CSS that next/font reads offline (NEXT_FONT_GOOGLE_MOCKED_RESPONSES), for dev and build in a sandbox.
const css = (fam) => `@font-face {
  font-family: '${fam}';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url(http://127.0.0.1:31111/fake.woff2) format('woff2');
}
`;
module.exports = {
  "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@100..900&display=swap": css("Noto Sans KR"),
  "https://fonts.googleapis.com/css2?family=Jua:wght@400&display=swap": css("Jua"),
};
