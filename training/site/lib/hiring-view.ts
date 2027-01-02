// 채용 현황 화면에서 공고의 지역과 모집 상태를 정해요. 브라우저에서도 쓰니 파일을 읽지 않아요.

/** 시·도와 그 이름을 여러 가지로 적은 말. 광주와 전남은 2026년 7월에 통합특별시가 됐어요. */
const SIDO: [string, RegExp][] = [
  ["서울", /^(서울|Seoul\b)/i],
  ["경기", /^경기/],
  ["인천", /^인천/],
  ["부산", /^부산/],
  ["대구", /^대구/],
  ["대전", /^대전/],
  ["울산", /^울산/],
  ["세종", /^세종/],
  ["광주·전남", /^(전남광주|광주(?!시)|전남|전라남도)/],
  ["전북", /^(전북|전라북도)/],
  ["강원", /^강원/],
  ["충북", /^(충북|충청북도)/],
  ["충남", /^(충남|충청남도)/],
  ["경북", /^(경북|경상북도)/],
  ["경남", /^(경남|경상남도)/],
  ["제주", /^제주/],
];
/** 시·도 없이 시·군·구부터 적은 공고. 중구, 서구처럼 여러 곳에 있는 이름은 넣지 않아요. */
const CITY: [string, RegExp][] = [
  ["서울", /^(강남|강동|강북|관악|광진|구로|금천|노원|도봉|동대문|동작|마포|서대문|서초|성동|성북|송파|양천|영등포|용산|은평|종로|중랑)구/],
  ["경기", /^(수원|성남|용인|고양|화성|부천|안산|안양|평택|시흥|김포|파주|의정부|광명|군포|하남|오산|이천|안성|의왕|과천|구리|남양주|양주|포천|여주|동두천)(시|\b|$|\s)/],
  ["부산", /^(기장군|해운대구|사하구|부산진구|수영구|연제구)/],
];
const ABROAD = /미국|일본|중국|싱가포르|영국|독일|프랑스|베트남|인도|캐나다|호주|해외/;

/** 시·도가 아닌 묶음. 선택 상자에서는 늘 맨 뒤에 둬요. */
export const OTHER_REGIONS = ["해외", "원격", "기타"];
export const REGIONS = [...SIDO.map(([name]) => name), ...OTHER_REGIONS];

const clean = (location: string) => location.trim().replace(/^(대한민국|한국)\s+/, "");
const firstOf = (list: [string, RegExp][], text: string) => list.find(([, re]) => re.test(text))?.[0];

/** 근무지를 시·도, 해외, 원격, 기타 가운데 하나로 바꿔요. 여러 곳이면 먼저 적은 곳이에요. 안 적힌 공고는 빈 글자예요. */
export function regionOf(location: string): string {
  const text = clean(location);
  if (!text || text === "미확인") return "";
  const home = firstOf(SIDO, text) ?? firstOf(CITY, text);
  if (home) return home;
  if (ABROAD.test(text)) return "해외";
  // 한글 없이 적은 곳은 한국(KR, Korea)이 아니면 해외예요
  if (!/[가-힣]/.test(text) && !/\b(KR|Korea)\b/i.test(text)) return /^remote\W*$/i.test(text) ? "원격" : "해외";
  return /^(원격|재택|전국 재택)/.test(text) ? "원격" : "기타";
}

/** 목록에 적는 짧은 근무지. "서울특별시 강남구, 3층"은 "서울 강남구", "경기 군포시, 수원시"는 "경기 군포시"로 줄여요. */
export function placeText(location: string): string {
  const region = regionOf(location);
  if (!region) return "";
  const text = clean(location);
  if (region === "해외") return (text.split(/\s*[;|]\s*/).find((x) => !/remote/i.test(x) || /^remote,/i.test(x)) ?? text).replace(/^remote,\s*/i, "");
  const short = (x: string) => x.split(/[,;·([/]/)[0].trim();
  if (OTHER_REGIONS.includes(region)) return short(location.trim()).split(/\s+/).slice(0, 2).join(" ");
  const words = text.split(/\s+/);
  const bySido = firstOf(SIDO, text);
  // 시·도 이름 바로 뒤에 쉼표나 괄호가 오면("경기; 상세 미확인") 시·도만 적어요
  if (bySido && /[,;·([/]/.test(words[0])) return region;
  const local = short((bySido ? words[1] : words[0]) ?? "");
  return local ? `${region} ${local}` : region;
}

/** 오늘 날짜(한국 시간), 2027-01-03 */
export const todayKst = (now = new Date()) => new Date(now.getTime() + 9 * 3600e3).toISOString().slice(0, 10);

/** 마감 글에서 마지막 날짜를 찾아요. 상시 채용이나 채용 시 마감이 함께 적혀 있으면 날짜만으로 마감을 정할 수 없어서 null이에요. */
export function lastDay(deadline = ""): string | null {
  if (!deadline || /rolling|상시|채용 시/i.test(deadline)) return null;
  const days: string[] = [];
  let year = "";
  for (const [, y, m, d] of deadline.matchAll(/(?<![\d-])(?:(\d{4})-)?(\d{2})-(\d{2})(?![\d-])/g)) {
    if (y) year = y;
    if (year) days.push(`${year}-${m}-${d}`);
  }
  return days.sort().at(-1) ?? null;
}

type Dated = { status: string; deadline: string };
/** 확인한 날에는 모집하던 공고도 마감일이 지나면 마감으로 바꿔요. 마감 날은 그날 끝까지 모집 중이에요. */
export function statusOn(job: Dated, today: string): string {
  if (job.status === "closed") return "closed";
  const day = lastDay(job.deadline);
  return day && day < today ? "closed" : job.status;
}
