import FoundationModels

let model = SystemLanguageModel.default

switch model.availability {
case .available:
    let session = LanguageModelSession(instructions: "문의를 배송, 교환, 결제, 기타 중 하나로 답해요")
    let answer = try await session.respond(to: "주문한 원두가 아직 안 왔어요")
    print(answer.content)
case .unavailable(.deviceNotEligible):
    print("이 기기에서는 쓸 수 없어요")
case .unavailable(.modelNotReady):
    print("모델을 아직 받는 중이에요")
case .unavailable(let reason):
    print("지금은 쓸 수 없어요", reason)
}
