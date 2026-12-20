# TFEL-Emby 图标库镜像

TFEL Emby 透明 PNG 图标库的完整镜像：图标 JSON 和全部 PNG 都在本仓库里，不依赖上游站点。

## 图标库链接

jsDelivr（推荐，国内加载较快）：

https://cdn.jsdelivr.net/gh/SanFenAi/TFEL-Emby@main/TFEL-Emby.json

GitHub raw（备用，图标地址也走 raw）：

https://raw.githubusercontent.com/SanFenAi/TFEL-Emby/main/TFEL-Emby-raw.json

## 说明

- `TFEL-Emby.json` 里的图标地址指向 jsDelivr CDN 上的本仓库 `icons/` 目录。
- `TFEL-Emby-raw.json` 里的图标地址指向 GitHub raw 上的本仓库 `icons/` 目录。
- 图标版权归原作者所有，本仓库仅作自用镜像备份。
- 重新同步上游：在 Actions 里手动运行 “Mirror TFEL Emby icons”，或修改 `scripts/mirror.py` 后推送。
