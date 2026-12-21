// 이 파일은 브라우저에서 돌아요. node main.js로는 실행하지 않아요.
// WORDS는 index.html이 먼저 불러온 words.js에 있어요.

// 6. 퀴즈 설정 (6단계에서 채워요)
// - 기본 설정 객체와 내 설정 객체를 만들고 펼치기로 합쳐요

// 3. 화면에서 쓸 태그를 querySelector로 찾아 둬요
// - #status, #card, #answer-form, #answer, #result, #next

// 지금 몇 번째 카드인지, 답을 냈는지, 채점 결과를 담을 변수를 만들어요

// 1단계에서 만든 checkAnswer, grade, scoreMessage를 옮겨 와요

// 3. showCard(word): 카드 안을 비우고 번호, 뜻, 예문을 새로 만들어 붙여요

// 4. 답을 보내면(submit) 채점하고 카드에 right나 wrong class를 붙여요

// 4. 다음 카드 버튼: 다음 카드를 그리고, 마지막이면 점수를 보여 줘요

// 5. loadWords(): 1초 뒤에 WORDS를 돌려주는 Promise를 만들어요

// 5. start(): await로 단어장을 기다렸다가 첫 카드를 그려요. 실패하면 안내를 띄워요
