# 物资归我 | Supplies4Us

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.uk.md">Українська</a>
</p>

<p align="center">
  <img src="preview.png" alt="Supplies4Us" width="240">
</p>

<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3864607331"><img src="https://img.shields.io/badge/Steam_%E5%88%9B%E6%84%8F%E5%B7%A5%E5%9D%8A-%E8%AE%A2%E9%98%85-2a475e?style=for-the-badge" alt="Steam 创意工坊: 订阅"></a>
</p>

<h3 align="center">女士们先生们，晚上好，我是本次航班的机长。</h3>

## 飞机会坠毁，幸存者会出车祸，他们带的东西都归你，前提是你赶在僵尸前面。

我们已经开始下降，比原计划稍微快了一点。请您留在座位上，直到飞机在农田里完全停稳，并分成若干段。如果您在地面上能听到这段广播，那么刚才那一声，您多半也听到了。

## 我们的机队

- **大飞机。** 三到五个箱子，每个航班只运一类货：药品、武器、食物或者零件。机组四人，其中几位仍在岗。偶尔还有一队士兵，也仍在岗。另外，附近走得到的各位，都会过来看看刚才是什么动静。
- **小飞机。** 一到三个人。有的是收了钱来航拍的，有的根本不该来，还带了霰弹枪。我们不便透露乘客信息，不过您可以看看他们的衣服和包。
- **地面交通。** 公路上的车祸。车稍微修一下还能开，钥匙就在现场某位的身上。
- **团队出行。** 他们为长途旅行备齐了一切，唯独缺了点运气。车况良好，满载物资。他们就站在车旁边。

## 抵达须知

- **您会听到我们。** 不管您在哪里，所有人都会听到，而且能听出方向。
- **您会看到我们。** 残骸上空有黑烟。火烧一天，烟冒两天。
- **请小心脚下。** 火焰只是烘托气氛，不伤人。机组就不好说了。
- **行李提取**开放十天，或者从第一位访客到达后算起五天，先到为准。错过了的话，物资就归我了，残骸和车会留下。

## 恕我们无法回答的问题

- **你们本来要去哪？** 我无权透露。
- **我们会报警吗？** 会的。您肯定能在电视和收音机的新闻里听到我们（需要 [State Emergency Network](https://steamcommunity.com/sharedfiles/filedetails/?id=3863207125)）。至于有没有人来，那就不好说了。
- **会有人来救我们吗？** 感谢您搭乘本次航班。

## 时刻表

| 世界天数 | 飞机 | 公路上 |
|---|---|---|
| 第 20 天以前 | 平均 3 天一架 | 平均 2 天一起 |
| 第 20 到 60 天 | 越来越少，最后平均 8 天一架 | 平均 2 天一起 |
| 第 60 天起 | 没有了。但还会有人说自己看见了 | 平均 3 天一起 |

飞机只会掉在空旷的农田里，远离建筑和安全屋。

## 小字条款

- 适用于 Build 42（42.23.0 或更新）。单人、多人都可以。
- 需要 [OpenSupplies](https://steamcommunity.com/sharedfiles/filedetails/?id=3864604039)，活都是它干的，我们只负责飞。
- 多人游戏：服务器和每个玩家都要装这两个 mod。
- 可以中途加进已有的存档。
- 游戏内支持英文和简体中文。
- 飞行途中请勿离机：如果从一个世界里卸载本 mod，已经在地上的残骸可能会变成别的烧毁车辆。

感谢您选择我们。虽然您也没得选。\
*物资归我。我们已经降落。*

---

## 给服主

几乎所有东西都能在沙盒选项的 **物资归我** 页面里改：频率、大飞机的比例、地点和距离、僵尸、物资、车辆、燃烧时间和声音。

**人和飞机带什么东西**，您也可以自己定。服务器每次启动，都会把本 mod 的全部清单写进 `Zomboid/mod_storage/supplies4us/loot.example.txt`。把它在同一个文件夹里复制成 `loot.txt`，改这一份：

```
[PlaneMedical]
# 物品 = 出现机会（百分比）, 数量
Base.Antibiotics = 45, 1-3
```

下一个事件就会生效，不用重启。没写的部分仍用 mod 自己的清单。写错的地方，服务器日志里会指出是第几行。

管理员可以手动触发每种事件：右键点地面，选 **OpenSupplies**。

**虚假报告：** 从第 60 天起，会播报坠机的 mod（比如 [State Emergency Network](https://steamcommunity.com/sharedfiles/filedetails/?id=3863207125)）会收到一些从未发生的坠机，那里只有僵尸。没装这类 mod 就不会有人知道。可以关掉。

## 给 mod 作者

想要别的事件？不用改这个 mod，用 [OpenSupplies](https://github.com/swinzy/pz-open-supplies) 自己写一个，一个 Lua 文件就够。

- `luajit tests/run.lua <游戏的 media 文件夹>`：不开游戏，检查名称和规则。
- `art/` 里是生成飞机的脚本。

## 许可证

代码和飞机模型：[MIT](LICENSE)。海报、图标和生成它们的脚本除外，见 [LICENSE-ARTWORK.md](LICENSE-ARTWORK.md)。没有使用任何游戏素材。

- [Steam 创意工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=3864607331)
- 创意工坊 ID：`3864607331`
- 模组 ID：`Supplies4Us`
