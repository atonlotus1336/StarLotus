# Connecting StarLotus to an n8n instance

**n8n Workflows** · [Understand](../docs/parts/n8n/README.md#understand) · [Install](../docs/parts/n8n/README.md#install) · [Configure](../docs/parts/n8n/README.md#configure)

<a href="../docs/parts/figures/n8n.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../docs/parts/figures/n8n-mobile.webp">
    <img src="../docs/parts/figures/n8n.webp" alt="Should the editor get a notification? At 8 a.m. a workflow requests a blog draft and checks the article body. Test with a manual trigger before enabling a schedule. Publishing is separate." width="100%">
  </picture>
</a>

**Can StarLotus reach your n8n server?** This pack answers that question. To see how a scheduled job could produce a blog draft, open the [illustrated workflow](../docs/parts/n8n/README.md#understand).

## Files in the pack

| File | Purpose |
|---|---|
| [Connection template](N8N-INTEGRATION-TEMPLATE.md) | Shows where to put the server address and a path to your own key file. |
| [PowerShell check](verify-n8n-binding.ps1) | Requests a one-item workflow listing from the configured API. |
| [Bash check](verify-n8n-binding.sh) | Performs the corresponding check in a Bash shell. |

## Read the result

Use a trusted test instance. Keep the key and local settings outside the kit and source control. From the folder containing these scripts, pass the path to your local settings file.

[PowerShell]

    .\verify-n8n-binding.ps1 -BindingsPath "..\..\private\bindings.local.yaml"

[bash]

    bash verify-n8n-binding.sh "/path/to/bindings.local.yaml"

A `LIVE` result confirms that the API request succeeded. The scripts do not run the workflow, inspect the latest article, verify a webhook or confirm delivery. To check a particular run, inspect the workflow history in your own n8n instance.

There is no workflow export in this pack. You build the steps and supply the credentials for each connected service.
