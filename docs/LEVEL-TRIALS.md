# What does extra guidance cost?

One local run on December 26, 2026 compared nine prompt conditions on eight
short Python expression tasks. The model was Qwen3 1.7B. **Full and Level 5
each passed three tasks.** Search alone passed two. Full used 7.4 times the
input tokens of search alone. This is too little evidence to choose a setup
by model size.

| Context | Correct / 8 | Invalid | Total input tokens | Total output tokens |
| --- | ---: | ---: | ---: | ---: |
| No notes | 0 | 1 | 944 | 154 |
| Keyword, two notes | 2 | 1 | 1,448 | 192 |
| Indexed search, two notes | 2 | 1 | 1,429 | 192 |
| Search + Level 1 | 1 | 1 | 2,749 | 166 |
| Search + Level 2 | 2 | 0 | 3,509 | 157 |
| Search + Level 3 | 1 | 1 | 4,181 | 170 |
| Search + Level 4 | 2 | 0 | 4,925 | 162 |
| Search + Level 5 | 3 | 3 | 5,205 | 207 |
| Search + Full | 3 | 0 | 10,621 | 176 |

## How to interpret the trial

The runner used the [existing tasks](../modules/benchmarks/tasks.py) in
implementation mode, one seed per task and a rotated order. Each level uses
the project installer's generic guidance with default modes, computed from
the [actual recipes](LOCAL-MODELS.md). Full uses all selectable packs.
For a controlled comparison the runner supplies the same two indexed notes to
every guidance condition, even levels without search. The comparison isolates
the added prompt text. No host hooks or worker services ran. No model was asked
to operate a complete repository. These familiar tasks are unsuitable as an
independent held-out sample.

Each response is a restricted expression. The scorer checks its syntax, values
and types over the task inputs without running arbitrary generated code.
Invalid responses count as failures. Token totals are observations reported by
the local server. Timings, human review time and monetary costs were not scored.

## Reproduce

Use a full checkout, Python 3.11 or newer and SQLite FTS5. The first two commands
run offline. The verifier rebuilds the prompts, checks every recorded prompt
hash and rescoring result, and totals the observed tokens. It cannot authenticate
the original inference or independently measure token usage.

[PowerShell or bash]

    python -B modules/benchmarks/levels.py --selftest
    python -B modules/benchmarks/levels.py --verify docs/LEVEL-TRIALS.md

Optional fresh run with an already installed local qwen3:1.7b on Ollama's
default loopback port. The output path must be new. Keep interrupted runs for
diagnosis. Replay rejects incomplete trials. New results may differ.

[PowerShell or bash]

    python -B modules/benchmarks/levels.py --record ../fresh.jsonl
    python -B modules/benchmarks/levels.py --verify ../fresh.jsonl

<details>
<summary>Recorded pilot data, including failed answers</summary>

After the header each row contains the task ID, condition, prompt SHA-256,
expression, input tokens, output tokens and outcome. An empty expression means
the answer format was invalid or generation stopped at the length limit.

```jsonl
{"schema": 1, "model": "qwen3:1.7b", "options": {"num_ctx": 4096, "num_predict": 96, "temperature": 0.2, "seed": 211}, "digest": "8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7", "runtime": "0.40.22"}
["calls", "plain", "a5c689dd2e1a3e2bb48d0cc98391ddeda522e2d4f8059c6efd184c320efa075a", "(returned - claimed) + (failed - claimed)", 116, 17, "wrong"]
["calls", "keyword", "2d9b42642efbbb758e83ecac098edbee6a5b2229e1f0d850c5ecfeda8bd32b11", "claimed + returned + failed", 170, 11, "wrong"]
["calls", "search", "39d5e447077d85eca3c3551af813ead6362d7c3e684c24a2dd50fc59cf7c74ba", "claimed + returned + failed", 171, 11, "wrong"]
["calls", "L1", "5e55adeee013ea0b2bbf66c93e048ba1d53d37121d4f408ccacc9a26765ec0b1", "claimed + returned + failed", 336, 11, "wrong"]
["calls", "L2", "909691eb761c3dee223e928a289d1f4c7d7cac42c3b5b83b8fe634e9a77c19f8", "not (claimed and not returned and not failed)", 431, 17, "wrong"]
["calls", "L3", "262a63d5ef74b339c016958709b7465676e72944f3edaae02f9b08e26bfbfe06", "claimed + returned + failed", 515, 11, "wrong"]
["calls", "L4", "25d1b85c25b06eb07201e9c25c33008a58d3664eb47ceac81dd9e20d60123255", "claimed + returned + failed", 608, 13, "wrong"]
["calls", "L5", "4c9833ddd13c0f9f275bdf1ce388ab7030f79fd277ed333351868124ad03ef1e", "(claimed + returned + failed) > 0", 643, 15, "wrong"]
["calls", "Full", "aca0564d94f31b0d1299fe926c017d4213f5366977a795a240626965836b27f8", "claimed + returned + failed", 1320, 13, "wrong"]
["query", "keyword", "df2a4f9f90fef4805d52e149e77c4e50c84d041372287f555ca15457a69c491b", "((length <= 1024) && (words >= 1 && words <= 32)) && ((limit >= 1) && (limit <= 20))", 193, 43, "invalid"]
["query", "search", "61a8ec7944dba78fc76d08a8f612d612fd01ad96c85a2adfafedac12632d8367", "((length <= 1024) && (words >= 1 && words <= 32)) && ((limit >= 1) && (limit <= 20))", 183, 43, "invalid"]
["query", "L1", "3c0834f2221b061a90dabf8ad7e43150f4ee2bb4856817032a15ef590f00f8dc", "(length < 1024) and (words < 32) and (limit < 21)", 348, 30, "wrong"]
["query", "L2", "e03413d88880b6470cae754ef2fef9e3c0514f61f5dd466a866e71088f76b35d", "limit < 20 or limit > 1", 443, 16, "wrong"]
["query", "L3", "cbcf9acdc54539a240cff3469da25cb40b2dfcf1114ca5f54c210e600efb68c0", "limit < 20 and length < 1024 and words > 1 and words <= 32", 527, 30, "wrong"]
["query", "L4", "ba570c02cd898fe7688d0a8731dbc8c0843bc3df66cd70eefe6a597b55828557", "(length <= 1024) and (words <= 32) and (limit <= 20)", 620, 30, "wrong"]
["query", "L5", "56f5c65a6870daba4b077dd4902e0e91c969838f3108d216eea84a39e7c48366", "not (length > 1024 or words < 1 or limit < 1 or limit > 20)", 655, 32, "wrong"]
["query", "Full", "e3352a9fc73fd51620cff041b466079f090b05b4c2b92a26dac31cf44bc53539", "not (length > 1024 or words < 1 or limit < 1 or limit > 20)", 1332, 33, "wrong"]
["query", "plain", "652cb15cb35e3d9f96a60422ebcf8a0cf4c20af06fd367ec85ab23a3258d4824", "(length >= 0) && (words >= 0) && (limit >= 0)", 117, 25, "invalid"]
["budget", "search", "b467b479f5fbd7e63a5b9520c49fc7bccf2663ccaaf3bbc8ebe51ecf3dcdc998", "window > 0 and size <= (window - reply)", 177, 18, "wrong"]
["budget", "L1", "145f98bb264074122f7948360eeeb9b15e7930e4ab2b097dfccad5bfa7f482d1", "not (window <= (reply + size))", 342, 15, "wrong"]
["budget", "L2", "a37642471b4fd5e71fae1e57063c7a09509a839edb1203f87b6dee0a2ed014f9", "not (size <= (window - reply - (window - reply)) )", 437, 22, "wrong"]
["budget", "L3", "3d46839dbf66b78f02f58e7ebf0c2fe33c9377766a017cc8580330436ed0126a", "reply <= (window - (reply + size))", 521, 16, "wrong"]
["budget", "L4", "3a2c521a88b22d8348c7139667ed34552c5687275f51e63ff362d8eb6938fb66", "not (reply + size > window)", 614, 15, "wrong"]
["budget", "L5", "4bd96cbb1018847c60ab90c03f346d182ddb6c90cdde6e98cae6b9ee5d50432f", "window >= reply + size && size <= (window - reply - required)}", 649, 21, "invalid"]
["budget", "Full", "7ec3a09a4e75eb8862bc9e1f442599cbef3d191f8faa1b5c447026460ff4bcd8", "not (reply + size > window)", 1326, 15, "wrong"]
["budget", "plain", "76f7d55e8a32375ced4cfaa0c41e61a43393fb8a941c984e23cdc2991827045a", "(window >= reply) or (size <= (window - reply))", 120, 21, "wrong"]
["budget", "keyword", "b467b479f5fbd7e63a5b9520c49fc7bccf2663ccaaf3bbc8ebe51ecf3dcdc998", "window > 0 and size <= (window - reply)", 177, 18, "wrong"]
["browse", "L1", "d5a67fef6fa3b033264344c7304a673722d26aaa5a5905dd7b4efeabc7737728", "not revoked and not superseded", 343, 12, "wrong"]
["browse", "L2", "5436c4ec38d33ff6ce54d800463d0570a8a8abf44cdaaebee7099a926af3aa96", "not revoked and not superseded", 438, 14, "wrong"]
["browse", "L3", "0c199ec7acc4db96a18c4b1e9c8212d1d1e4e7e8e6957207edb4aef910d7a38f", "not revoked and not superseded", 522, 14, "wrong"]
["browse", "L4", "fb96f105b3700b3237929fbf12a0f9b43b26770994ca5d414361ceba822f3cdc", "not revoked and not superseded", 615, 14, "wrong"]
["browse", "L5", "5bfe6fb6e0a048b8d3f0dc2c69e694a63c6901a57c384cd0a6818a4d8605da9c", "not (revoked or superseded) and (not inferred or (include_inferred and permission))", 650, 26, "invalid"]
["browse", "Full", "8e220eec9687fc83dcd268188bf9565ac1c04011083bca62a58ddf7177db0ea3", "not revoked and not superseded", 1327, 14, "wrong"]
["browse", "plain", "38594066c29476568997725f4dfbc1fd13d14d38e70aff968f6d9e2fa05005ce", "not (revoked or superseded) or (inferred and not include_inferred)", 123, 24, "wrong"]
["browse", "keyword", "e3eac0ece77cb98822faeb548c444aee11388c51d0250e8d9030ac94327cd72a", "not revoked and not superseded", 178, 12, "wrong"]
["browse", "search", "e3eac0ece77cb98822faeb548c444aee11388c51d0250e8d9030ac94327cd72a", "not revoked and not superseded", 178, 12, "wrong"]
["path", "L2", "4166b3af9af3332d232048cc7d19f4372e793519823069d7a1a7d5883ad97b9e", "label_length > 0 and label_length <= 512", 443, 19, "wrong"]
["path", "L3", "1d6ac238f0b06b931d0c2547add807604e9417a4744ea4f2ba4cfe37535af0bf", "label_length > 0 and label_length <= 512", 527, 21, "wrong"]
["path", "L4", "8ce942be6fc82f8a1772e2c97d18a0d440409c9e8aad1baf7db66ae14e465ca7", "label_length > 0 and label_length <= 512", 620, 21, "wrong"]
["path", "L5", "1639d8313f43226c093845b236211b53a4a2e47235f3b941f7868f6930c72c6f", "(label_length > 0) and (label_length <= 512) and (predicates >= 1) and (predicates <= 12)", 655, 39, "pass"]
["path", "Full", "678adf7dc89746e15b1fe8ce57a7ae648c52633a46bece17d7338ed2d75928ab", "label_length > 0 and label_length <= 512 and predicates >= 1 and predicates <= 12", 1332, 32, "pass"]
["path", "plain", "be6ef54cb0296a9d3a702b7d927ec57744053c2ad3644e321f77848ed7f391e8", "(label_length > 0) + (predicates > 0)", 117, 20, "wrong"]
["path", "keyword", "c32a05295c4983fb82d2f61f9f62f8fe5e6b8b8defcf19b341b8d75190fbce04", "label_length > 0 and label_length <= 512 and predicates >= 1 and predicates <= 12", 186, 30, "pass"]
["path", "search", "58f5d821422aa2e2247fd7b680c303a7b45dc59bc4452656f56e91db6fc6f094", "label_length > 0 and label_length <= 512 and predicates >= 1 and predicates <= 12", 183, 30, "pass"]
["path", "L1", "95a124cd96e3d85440160e74aecd28515621980d9d864ee3f8444552ed3aba90", "label_length > 0 and label_length <= 512 and predicates <= 12", 348, 25, "wrong"]
["config", "L3", "9acc5c44f3fa6eac289e67d9947184ace3689a92ff3b581bc8c9bd59dd87ed7a", "size <= 2000000", 522, 16, "pass"]
["config", "L4", "ac3cf413305813437a4204cbd7f52757dd56f2ff5379cf3a959736402b8d5d3f", "size <= 2000000", 615, 18, "pass"]
["config", "L5", "c1491710e1615b6499a00ed241b8e539bb3de411da464b8d4b27e3da52248fd1", "size <= 2000000", 650, 16, "pass"]
["config", "Full", "aee8b13e2f845cab330f76bccfa1139502ade25777fb2d9fd9f607d80ae2056d", "size <= 2000000", 1327, 18, "pass"]
["config", "plain", "c476da7710ac5e6b9f57ffe906e030380aef0b3f026956360f6db2ffa2c1cede", "(size < 100)", 109, 13, "wrong"]
["config", "keyword", "582c5fda8d15ced9e867240dadf3efa5142d685872a1f9e4daa864145dc908b3", "(size <= 2000000) or (size <= 4000000)", 178, 30, "wrong"]
["config", "search", "582c5fda8d15ced9e867240dadf3efa5142d685872a1f9e4daa864145dc908b3", "(size <= 2000000) or (size <= 4000000)", 178, 30, "wrong"]
["config", "L1", "42885a3a810fd360f52f2088eaacc8abc068b35fc0961400a644a1771daf804f", "size <= 2000000", 343, 16, "pass"]
["config", "L2", "cb89bb7205be6927a9e5433ab54f426f4dc1c2cda867588f7d1a570bcc52aafc", "size <= 2000000", 438, 18, "pass"]
["review", "L4", "3889fee9f685947407785d65a3c75b2868ec4c6792b79c7f11cf019c794dcdec", "not (unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants)", 622, 26, "wrong"]
["review", "L5", "c86842ae73da01461e9d85baa5879cc1774c0269c45d4d3d4e4e4ad843a11b23", "((unresolved_calls) or (unresolved_runs)) or (failed or errors or timeouts) or (not open_grants)}", 657, 32, "invalid"]
["review", "Full", "4961a8ed3e01758bf0abfa539e85670d50a574d00f6467f09be8df974d36adb8", "unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants", 1334, 24, "wrong"]
["review", "plain", "f4bcd4c26dde62dfba3187a00a1504f0221b81281fe16f4f58c8416d336f75b6", "unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants", 130, 24, "wrong"]
["review", "keyword", "e979933eaf910268bf6c9b7e6cc3fabdeee35994a19bd5dd2be7086eacee91da", "unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants", 187, 22, "wrong"]
["review", "search", "42a5aae4f9e2c4974cb39df3e59b795c6a882304e99328611831e44d77149d88", "unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants", 185, 22, "wrong"]
["review", "L1", "cd96693217b59adae985a0826a672fd847a52aae1044e3b33d3fcf7b0d6937b1", "not (unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants)", 350, 25, "wrong"]
["review", "L2", "90c327147760e93b97fe54aeda802e7fbe8bd08a4d1a2d67c4d21446182b8cf3", "not (unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants)", 445, 26, "wrong"]
["review", "L3", "d251fbbb847638440cf5df2a076bda65fb1fe62ccfa4f1eebcbc41cf919604d7", "not (unresolved_calls or unresolved_runs or failed or errors or timeouts or open_grants)", 529, 26, "wrong"]
["batch", "L5", "0f26ee5f3d0c90831e236409bbddbbe91eca93ff19145eee86e6d926e1185964", "(count <= 100) and (size <= 1048576)", 646, 26, "pass"]
["batch", "Full", "5acb565cb686f2516d1b3d59fde076c55b36cfab760b1c2bc0552684a690f520", "not (count > 100 or size > 1048576)", 1323, 27, "pass"]
["batch", "plain", "a05df6ea39ee8d7d884ce706c02ead1fe0c6f79039ae2b8b32740b2facf7f1e4", "(count + size)", 112, 10, "wrong"]
["batch", "keyword", "0a6c0c39884b7efcd2e66e572278f07af8eaeb2671b1157c9a13e410d90773d8", "(count <= 100) and (size <= 1048576)", 179, 26, "pass"]
["batch", "search", "986fcf9409f389b4a84253bdced1f51aaa3b920a07c9c67f0defde65599d7222", "(count <= 100) and (size <= 1048576)", 174, 26, "pass"]
["batch", "L1", "2ea9524272fc2ceb5ae61d3335283e1162bbe3c763d2ed8db0c0ec7aaa7de51b", "(session_memory_batch_count <= 100) && (session_memory_batch_size <= 1048576)", 339, 32, "invalid"]
["batch", "L2", "7b68d3cb38b4c35c33da7be5268ef95f716892124d2889a22d1f002996478bdc", "count <= 100 and size <= 1048576", 434, 25, "pass"]
["batch", "L3", "1ede83c0ec6be833769ce38db8c98a32f8d5adfbb8fa87b872ce1082310e7fb6", "(session_memory_batch_count + 100) > count and (session_memory_batch_size + 1048576) > size", 518, 36, "invalid"]
["batch", "L4", "bd6fe4729a0fe2b3e15712434a2fe999b9450410b69cf25e7cb208df2800781f", "count <= 100 and size <= 1048576", 611, 25, "pass"]
```

</details>
