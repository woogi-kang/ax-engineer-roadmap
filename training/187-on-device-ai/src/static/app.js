const RULES = `손님 문의를 읽고 분류 하나를 골라요.
- 배송: 배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실
- 교환: 받은 물건을 다른 물건이나 새 물건으로 바꾸고 싶음
- 결제: 결제 오류, 이중 결제, 환불, 영수증, 할인과 쿠폰
- 기타: 위 셋에 해당하지 않는 문의`;

const SHAPE = {
  type: "object",
  properties: { label: { type: "string", enum: ["배송", "교환", "결제", "기타"] } },
  required: ["label"],
};

// 확인할 때와 모델을 부를 때 같은 조건을 넘겨요
const OPTIONS = {
  expectedInputs: [{ type: "text", languages: ["ko"] }],
  expectedOutputs: [{ type: "text", languages: ["ko"] }],
};

const MESSAGES = {
  none: "이 브라우저에는 내장 모델 기능이 없어요. 문의는 우리 서버로 보내요.",
  unavailable: "내장 모델이 이 기기나 한국어를 지원하지 않아요. 문의는 우리 서버로 보내요.",
  downloadable: "모델을 받으면 내 기기에서 답해요. 그 전까지는 우리 서버로 보내요.",
  downloading: "모델을 받고 있어요. 다 받을 때까지는 우리 서버로 보내요.",
  available: "내장 모델이 준비됐어요. 문의가 이 기기를 떠나지 않아요.",
};

const $ = (id) => document.getElementById(id);

async function checkModel() {
  if (!("LanguageModel" in window)) return "none";
  return await LanguageModel.availability(OPTIONS);
}

function pickPlace(status) {
  return status === "available" ? "device" : "server";
}

async function askDevice(text) {
  const session = await LanguageModel.create({
    ...OPTIONS,
    initialPrompts: [{ role: "system", content: RULES }],
  });
  const answer = await session.prompt(text, { responseConstraint: SHAPE });
  session.destroy();
  return JSON.parse(answer).label;
}

async function askServer(text) {
  const response = await fetch("/classify", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(`서버 오류 ${response.status}. ${data.detail}`);
  return data.label;
}

async function showStatus() {
  const status = await checkModel();
  $("status").textContent = MESSAGES[status];
  $("download").hidden = status !== "downloadable";
  return status;
}

async function onAsk() {
  $("result").textContent = "";
  $("place").textContent = "묻고 있어요";
  $("place").className = "";
  try {
    const place = pickPlace(await showStatus());
    const text = $("text").value;
    const label = place === "device" ? await askDevice(text) : await askServer(text);
    $("result").textContent = label;
    $("place").textContent = place === "device" ? "내 기기에서 답했어요" : "우리 서버에서 답했어요";
    $("place").className = place;
  } catch (error) {
    $("place").textContent = error.message;
    $("place").className = "error";
  }
}

async function onDownload() {
  try {
    const session = await LanguageModel.create({
      ...OPTIONS,
      monitor(m) {
        m.addEventListener("downloadprogress", (event) => {
          $("status").textContent = `모델을 받고 있어요. ${Math.round(event.loaded * 100)}%`;
        });
      },
    });
    session.destroy();
    await showStatus();
  } catch (error) {
    $("status").textContent = `모델을 받지 못했어요. ${error.message}`;
  }
}

$("ask").addEventListener("click", onAsk);
$("download").addEventListener("click", onDownload);
showStatus();
