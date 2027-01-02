import Link from "next/link";
import { library } from "@/lib/library";
import { STAGE_SHOW } from "@/lib/library-show";
import { OrgTile, orgShort } from "./LibShow";
import "./case-matrix.css";

const STAGES = ["pilot", "limited-operation", "operation", "adjusted-operation"];

/** 공개 사례를 도입 단계(가로)와 성과 공개(세로)로 놓은 그림. 휴대폰에서는 단계마다 네모로 세어 보여 줘요. */
export default function CaseMatrix() {
  const { pub } = library();
  const at = (stage: string, open?: boolean) => pub.filter((p) => p.stage === stage && (open === undefined || (p.verify !== "none") === open));
  const unknown = at("unknown").length;
  return (
    <div className="cmx">
      <table>
        <colgroup>
          <col />
          {STAGES.map((s) => (
            <col key={s} className={`s-${s}`} />
          ))}
        </colgroup>
        <thead>
          <tr>
            <td />
            {STAGES.map((s) => (
              <th key={s} scope="col">
                {STAGE_SHOW[s]} {at(s).length}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {[true, false].map((open) => (
            <tr key={String(open)}>
              <th scope="row">{open ? "성과를 공개" : "공개 안 함"}</th>
              {STAGES.map((s) => (
                <td key={s}>
                  <div>
                    {at(s, open).map((p) => (
                      <Link key={p.id} href={`/library/public/${p.id}/`} aria-label={`${p.org}: ${p.w}`} title={orgShort(p.org)}>
                        <OrgTile id={p.id} org={p.org} size="sm" />
                      </Link>
                    ))}
                  </div>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="cmx-note">단계를 알 수 없는 {["", "한", "두", "세", "네"][unknown] ?? unknown} 곳은 뺐어요.</p>
      <div className="cmx-m">
        <ul>
          {[...STAGES, "unknown"].map((s) => (
            <li key={s}>
              <Link href={`/library/public/?stage=${s}`}>
                <span>
                  <b>{STAGE_SHOW[s]}</b>
                  <small>{at(s).length}곳</small>
                </span>
                <span role="img" aria-label={`성과를 공개한 곳 ${at(s, true).length}, 공개하지 않은 곳 ${at(s, false).length}`}>
                  {[...at(s, true), ...at(s, false)].map((p) => (
                    <i key={p.id} className={p.verify === "none" ? undefined : "on"} />
                  ))}
                </span>
              </Link>
            </li>
          ))}
        </ul>
        <p>
          <span>
            <i className="on" />
            성과를 공개한 곳
          </span>
          <span>
            <i />
            공개하지 않은 곳
          </span>
        </p>
      </div>
    </div>
  );
}
