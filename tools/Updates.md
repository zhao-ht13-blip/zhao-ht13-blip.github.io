# 每月核对新成果

`discover.py` 读取 [OpenAlex 作者 A5064523954](https://openalex.org/A5064523954) 的全部作品集合（`corpus=all`）和 [ORCID 0000-0002-4915-9165](https://orcid.org/0000-0002-4915-9165) 的公开记录，与 `data/papers.json` 比对。检查只生成候选清单。它不会修改网站、提交代码、发布未核实成果，也不会回写任何学术账号。

## 如何运行

- **GitHub 上运行**　将 `.github/workflows/check.yml` 放在默认分支，启用 Actions。在 **Actions → Check publications → Run workflow** 手动运行一次。之后计划在每月 1 日北京时间 09:17 执行（UTC 01:17）。运行结束后，在该次运行的 **Artifacts** 下载 `candidates`，解压查看 `candidates.json`。保留期设为 45 天，实际受仓库设置约束。公开仓库中有读取权限的用户可下载产物，请勿向源数据或清单添加私有信息。
- **本地运行**　使用 Python 3.11 或更高版本，无须安装第三方库。从仓库根目录运行下方命令。省略 `--output` 时，报告保存在临时目录，终端打印文件路径。自选输出路径会覆盖同名文件，请将它放在站点目录之外。

```sh
python tools/discover.py --output ../candidates.json
```

OpenAlex 支持在共享限额内匿名调用。若出现 HTTP 429，可稍后重试或在 **Settings → Secrets and variables → Actions → New repository secret** 中保存 `OPENALEX_API_KEY`。本地运行时可用同名环境变量。不要把密钥写进代码、工作流文件或公开数据。

## 如何审阅

先看 `complete` 和 `errors`，再看 `candidates` 与 `warnings`。只有两项来源都成功时 `complete` 才为真。这个标记仅表示此次请求完成，不表示两库覆盖所有成果。ORCID 同一作品可能有多个摘要记录，因此 `source_record_counts` 为比对前的来源记录数，不等于论文篇数。

| 标记 | 核查动作 |
| --- | --- |
| `new_doi` | 打开 DOI 及来源链接，核对作者、合作者、单位、期刊和年份。 |
| `new_title_without_doi` | 按完整题名搜索，检查是否为已有论文的译名、会议版、未登记 DOI 的成果或专利。 |
| `add_doi_to_existing` | 本地已有同题名无 DOI 记录。核实为同一版本后给原记录补 DOI。 |
| `check_different_doi`、`check_same_title_multiple_dois` | 同题名出现不同 DOI。核对版本、勘误或重复收录，保留独立成果的标识。 |
| `duplicate_local_doi`、`duplicate_local_title` | 复核本地重复项，避免删除同名但不同的论文。 |
| `retraction_flag` | 到出版社核实撤稿或其他公告，确认前暂停新增或推荐该记录。 |

脚本优先匹配 DOI，会统一大小写，并移除常见 DOI 链接前缀。无 DOI 时按标准化题名比对，忽略空格、标点和字母大小写。不同语言、题名变动和同名文献仍需人工判断。相同 DOI 的记录不会触发题录变更提醒。两库都缺失的新成果也无法自动发现。

确认新增成果后，按 `data/papers.json` 中同类记录的字段补录，保留完整作者顺序。核实共享许可后再加全文链接，重新生成并预览页面，复查 DOI、作者及下载路径。最后提交审阅通过的修改，随后再次运行检查。请勿用 `candidates.json` 直接覆盖线上题录，也不要把它提交到公开仓库。

## 异常处理

来源请求失败或结果为空时，脚本按失败处理并返回非零退出码。工作流会显示错误，尽量保留可用来源的部分结果。若本地题录损坏或执行环境异常，可能没有可下载文件。GitHub 失败通知取决于账号的 Actions 通知设置。大量候选或警告不会自行触发发布。

[GitHub 的定时规则](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)说明，平台繁忙时可能延迟或漏跑，公开仓库连续 60 天无活动时定时任务会被自动停用。每两个月核对最近运行时间。若停用，在 **Actions → Check publications** 重新启用工作流并手动补跑。
