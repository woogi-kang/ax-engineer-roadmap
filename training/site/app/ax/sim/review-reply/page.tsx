import type { Metadata } from "next";
import SimReviewReply from "@/components/sim/SimReviewReply";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/review-reply/",
  title: "환불해 드리겠습니다",
  description: "가상의 디저트 가게에서 AI가 올린 리뷰 답글을 읽고, 낱말을 직접 쳐서 위험한 약속을 붙잡는 거름망을 만들어 답글 20건으로 채점해요.",
  noindex: true,
});

export default function ReviewReplySim() {
  return (
    <div className="ax-study">
      <SimHead slug="review-reply" />
      <SimReviewReply />
    </div>
  );
}
