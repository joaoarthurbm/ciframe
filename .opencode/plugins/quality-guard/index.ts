import { spawnSync } from "node:child_process"
import { appendFileSync } from "node:fs"
import { join } from "node:path"

export default {
  id: "quality-guard",

  async setup(ctx) {
    const root = ctx.location.project.directory
    const logFile = join(root, ".git", "quality-guard.log")

    function log(message) {
      appendFileSync(
        logFile,
        `[${new Date().toISOString()}] ${message}\n`
      )
    }

    log("Plugin carregado.")

    await ctx.permission.hook("evaluate", async (event) => {
      if (event.action !== "shell") return

      const commands = event.resources.join("\n")

      log(`Evento recebido: ${commands}`)

      const isCommit = event.resources.some((resource) =>
        /\bgit(?:\.exe)?\s+(?:(?:-[^\s]+|--[^\s]+)(?:\s+\S+)?\s+)*commit\b/i.test(resource)
      )

      if (!isCommit) return

      log("Tentativa de commit detectada. Executando sensor.")

      const result = spawnSync(
        "C:\\Users\\User\\AppData\\Local\\Programs\\Python\\Python314\\python.exe",
        ["-X", "utf8", "sensor.py"],
        {
          cwd: root,
          encoding: "utf8",
          windowsHide: true,
        }
      )

      if (result.stdout) log(result.stdout)
      if (result.stderr) log(result.stderr)

      if (result.error || result.status !== 0) {
        const reason = result.error
          ? result.error.message
          : `Código de saída: ${result.status}`

        log(`COMMIT BLOQUEADO: ${reason}`)

        event.effect = "deny"
        event.message =
          "COMMIT BLOQUEADO pelo Quality Guard. O sensor reprovou o código ou não pôde ser executado."

        return
      }

      log("SENSOR APROVADO. Commit autorizado.")
    })
  },
}
