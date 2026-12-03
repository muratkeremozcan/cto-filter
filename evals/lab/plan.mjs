import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";

// The skill loads these de-ai references by absolute path; the lab supplies pinned copies under those paths.
const COMPANIONS = ["ai-tells.md", "murat-voice.md", "technical-writing.md"];

export function assemblePrompt(runnerPrompt) {
  const skill = resolve("skills/cto-filter/SKILL.md");
  const companions = resolve(".cto-filter-lab/de-ai/references");
  const source = [
    `<artifact path="SKILL.md">\n${readFileSync(skill, "utf8")}\n</artifact>`,
    ...COMPANIONS.map(
      (name) =>
        `<artifact path="~/.claude/skills/de-ai/references/${name}">\n${readFileSync(join(companions, name), "utf8")}\n</artifact>`,
    ),
  ].join("\n");
  const separator = "\n----- request -----\n";
  const requestStart = runnerPrompt.indexOf(separator);
  if (requestStart < 0) throw new Error("Expected the skill runner's request separator");
  const request = runnerPrompt.slice(requestStart + separator.length);
  return [
    "Follow the supplied skill and the references it loads. The lab provides their exact current bytes.",
    source,
    request,
  ].join("\n\n");
}
