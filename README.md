# 邮件客户端管理工具（MailClientManager）

在 Windows 上管理多个邮箱，离线阅读邮件，把正文和附件归档到本机。软件由个人开发者免费提供，应用源码暂未公开。

<!-- latest-release:start -->

**[下载 Windows 安装包 v0.9.57](https://github.com/coderjackzhangwg/MailClientManager-Downloads/releases/download/v0.9.57/MailClientManager-Setup-0.9.57.exe)** · [v0.9.57 更新与升级说明](https://github.com/coderjackzhangwg/MailClientManager-Downloads/releases/tag/v0.9.57) · [SHA256SUMS.txt](https://github.com/coderjackzhangwg/MailClientManager-Downloads/releases/download/v0.9.57/SHA256SUMS.txt)

改进 Exchange 发信和清理异常的回执处理。程序允许向服务器提交后，如果连接中断，会直接报告异常，减少等待。结果不明时仍需核对，不会自动重发或重新删除。保留 0.9.56 的草稿、附件、发送记录和清理界面改进。

<!-- latest-release:end -->

[使用指南](docs/USER_GUIDE.md) · [历史版本](https://github.com/coderjackzhangwg/MailClientManager-Downloads/releases) · [问题反馈](https://github.com/coderjackzhangwg/MailClientManager-Downloads/issues)

## 安装和升级

**已安装 0.9.53 及以上版本**时，在「更多 → 软件更新」检查更新。支持「下载并安装」的版本会在你确认后下载，校验通过并等发信等任务结束后，自动退出并打开安装向导。也可以「仅下载」。详见[检查和安装更新](docs/USER_GUIDE.md#10-检查和安装更新)。

**首次安装或从旧版手动升级**请按以下步骤操作。

1. **升级前**，先备份重要邮件。等发送、归档和清理任务结束，从控制中心退出程序。请保留原有数据库、缓存和归档目录。
2. 下载上方的 `.exe` 安装包和同一版本的 `SHA256SUMS.txt`。在下载目录打开 PowerShell，运行 `Get-FileHash -Algorithm SHA256 .\MailClientManager-Setup-*.exe`。找到本次下载的文件名，核对它的哈希值与校验文件中的第一列是否一致。如果不一致，请勿运行。
3. 运行安装包，按向导安装。首次使用时添加邮箱账号。覆盖升级后，确认版本、邮箱连接和自动清理设置。需要保留服务器邮件时，请在「空间与自动归档」中暂停自动清理。

GitHub 自动生成的 `Source code` 压缩包只包含下载仓库的文件。遇到 Windows 安全警告时，请先核实下载来源，保留系统安全防护。

## 主要功能

- **收发和搜索**。通过 EWS 或 IMAP/SMTP 连接邮箱，在本机阅读、搜索和发送邮件。可用的连接方式取决于邮件服务商和管理员的设置。
- **写信和回复**。选择全部回复、抄送或密送，按邮箱设置签名。正文支持基本格式，草稿和新添加的附件自动保存到本机。
- **离线阅读**。每个账号可以选择在线阅读、打开后缓存，或在后台下载完整邮件。Exchange 邮件下载较慢时，可在「在线邮件」里点「先看纯文字」。预览不含附件和图片，离线阅读仍需下载完整邮件。
- **Foxmail 本地网关**。通过本机网关收发邮件，在只读的 `LocalArchive` 文件夹中查阅归档邮件及附件。
- **归档和迁移**。将邮件连同附件保存为独立的 EML 文件。迁移到新磁盘时支持断点续传，校验完成后再切换目录，保留原文件。
- **备份与恢复**。在「数据保护中心」备份账号配置、数据库和归档，验证文件后可预览恢复。临时下载缓存和 Windows 凭据管理器中的密码不在备份内，请先将重要邮件长期保存。
- **邮箱空间管理**。查看占用空间，按需归档并核对原件。清理结果区分删除前核对失败与服务器回执待核对，长邮件 ID 可展开查看。永久删除无法撤销，请先确认授权和备份。
- **托盘与更新**。可隐藏到系统托盘继续运行，也可以在软件内检查新版本、阅读更新说明、下载并校验安装包。选择「下载并安装」并确认后，可在校验通过、任务结束时自动打开安装向导。

## 隐私与反馈

邮件和归档保存在本机，部分内容未加密。软件按设置连接邮箱服务商，检查更新时会访问 GitHub。默认不会把邮件正文、附件、密码或日志上传给开发者。处理公司或他人的邮箱前，请确认已获授权并遵守相应的保密和归档要求。

遇到问题可先查阅[常见问题与排障](docs/USER_GUIDE.md#12-常见问题与排障)，或在 [Issues](https://github.com/coderjackzhangwg/MailClientManager-Downloads/issues) 中提供版本号和复现步骤。**请勿公开密码、邮件、附件、公司机密或未经脱敏的日志。**

此仓库用于发布安装包和使用说明。许可与隐私条款以安装程序内的文件为准。第三方组件遵循各自的许可证。
