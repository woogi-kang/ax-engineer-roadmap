import Role from "./Role";
import Analysis from "./Analysis";
import Automation from "./Automation";
import Models from "./Models";
import Local from "./Local";
import Knowledge from "./Knowledge";
import Agents from "./Agents";
import Workflow from "./Workflow";
import Enterprise from "./Enterprise";
import Operations from "./Operations";
import { Environment, Adoption, Priority, Sourcing, Rollout } from "./Fieldwork";

const graphics = {
  role: Role, environment: Environment, adoption: Adoption, enterprise: Enterprise, analysis: Analysis,
  priority: Priority, models: Models, sourcing: Sourcing, automation: Automation, knowledge: Knowledge,
  agents: Agents, workflow: Workflow, local: Local, operations: Operations, rollout: Rollout,
};

export default function LessonGraphic({slug}: {slug: string}) {
  if (!Object.hasOwn(graphics, slug)) throw new Error(`Missing lesson diagram for ${slug}`);
  const Graphic = graphics[slug as keyof typeof graphics];
  return <figure className="ax-graphic" aria-label="직접 조작해 보는 수업 도해"><Graphic /></figure>;
}
