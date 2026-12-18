import Role from "./Role";
import RoleBoundary from "./RoleBoundary";
import Analysis from "./Analysis";
import Automation from "./Automation";
import Models from "./Models";
import Local from "./Local";
import Knowledge from "./Knowledge";
import Agents from "./Agents";
import Workflow from "./Workflow";
import Enterprise from "./Enterprise";
import Operations from "./Operations";
import Orientation from "./Orientation";
import Setup from "./Setup";
import Adoption from "./Adoption";
import Discovery from "./Discovery";
import Evaluation from "./Evaluation";
import DataContract from "./DataContract";
import Integration from "./Integration";

const graphics = {
  orientation: Orientation, setup: Setup, adoption: Adoption,
  discovery: Discovery, evaluation: Evaluation, "data-contract": DataContract, integration: Integration,
  role: RoleBoundary, contract: Role, analysis: Analysis, automation: Automation, models: Models, local: Local,
  knowledge: Knowledge, agents: Agents, workflow: Workflow, enterprise: Enterprise, operations: Operations,
};

export default function LessonGraphic({slug}: {slug: string}) {
  if (!Object.hasOwn(graphics, slug)) throw new Error(`Missing lesson diagram for ${slug}`);
  const Graphic = graphics[slug as keyof typeof graphics];
  return <figure className="ax-graphic" aria-label="직접 조작해 보는 수업 도해"><Graphic /></figure>;
}
