# 后台访问

## AIHelp

### 客服后台地址

- `test`：`https://local.aihelp.net/dashboard/#/manual/tickets/?queryType=15`
- `aihelp`：`https://aihelp.net/dashboard/#/manual/tickets/?queryType=15`
- `aihelpcn`：`https://aihelpcn.net/dashboard/#/manual/tickets/?queryType=15`
- `intl_prerelease`：`https://prerelease.aihelp.net/dashboard/#/manual/tickets/?queryType=15`
- `cn_prerelease`：`https://prerelease.aihelpcn.net/dashboard/#/manual/tickets/?queryType=15`
- `aviagame`、`bilibili`、`aosu` 等私有化环境：用 `aihelp-wiki` 读页面 `8671950`（测试网址和账号分享）

### 运营后台地址

- `test`：`https://local.aihelp.net/newoperationconsole/`
- `aihelp`：`https://aihelp.net/newoperationconsole/`
- `aihelpcn`：`https://aihelpcn.net/newoperationconsole/`

### 页面与接口路径

- AIHelp 各环境 WebElva/console 后台页面在对应域名下的 `/dashboard/`，首页为 `/dashboard/#/manual/tickets/?queryType=15`；后台接口调用路径使用 `/console/api/...`，例如 `https://local.aihelp.net/console/api/store/googlereview/reviewsstatistics`；不要直接按根路径、裸 `/api` 或 `/console/<controller>` 路径猜测。

### 后台登录态

- 测试后台接口时，按上面的后台地址打开对应环境，使用浏览器已有的登录态；未登录时请用户在浏览器登录。
- 操作前必须先从 `GET /console/api/common/home/loadimportant` 的返回中确认 `accountId`，该接口在打开后台页面时会自动请求。确认前只打开页面，不调用其他接口，不点击任何操作。
- `accountId` 为 `98`：`test`、`aihelp`、`aihelpcn`、`intl_prerelease`、`cn_prerelease` 都可以直接操作。
- `accountId` 不是 `98` 或读不到：视为客户租户，立即停止，查询和修改都不执行。告诉用户当前环境、租户名、租户 ID 和要做的操作，得到明确同意后才能继续；同意只对这一次操作有效。
- `aviagame`、`bilibili`、`aosu` 是独立部署，任何租户（包括 `98`）都按上一条先确认。
- 每次操作前重新确认 `accountId`；不同环境的登录态互相独立，要分别确认。
- 单独调用接口时，请求头带 `appkey`（固定为 `aihelp`）、`nonce`、`timestamp`（毫秒）、`sign`。签名方法：请求参数（GET 取 query，其他取 JSON body）与前三项合并，按 key 排序拼成 `k=v&k=v`，对象和数组的值用紧凑 JSON，末尾直接接上 `md5(appkey + timestamp)`，再取一次小写 md5。
- 返回 `90023` 表示没有权限，不是登录失效。

## ilocalize / go2global

### 后台地址

- `local`：`https://local.ilocalize.net/`
- `国际`：`https://console.ilocalize.net/`

### 后台登录态

- `local` 和 `国际` 都直接使用浏览器已有的登录态，不需要先确认租户；未登录时请用户在浏览器登录。
