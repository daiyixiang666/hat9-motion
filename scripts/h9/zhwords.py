"""One Chinese word splitter for the whole skill: jieba, plus words of today's videos that its dictionary does not have.
Without them a line or a subtitle page can end inside 月活, 破亿 or 提示词.

cutter() -> the jieba module, or None when it is not installed (every caller has its own fallback)."""
import warnings

WORDS = """
月活 日活 周活 破亿 破万 破千 上亿 过万 净赚 毛利率 净利率 净利润 市盈率 客单价 复购率 转化率 完播率 点击率 留存率 渗透率
插混 纯电 增程 续航 出海 下沉市场 私域 公域 涨粉 掉粉 带货 种草 出圈 出片 口播 配音 配乐 音效 动效 特效 字幕 分镜 运镜 转场
剪辑 剪映 竖屏 横屏 短视频 长视频 中长视频 自媒体 创作者 博主 粉丝 弹幕 封面 标题党 大模型 智能体 提示词 上下文 多模态 开源 闭源
算力 显卡 推理 微调 蒸馏 人工智能 机器学习 小红书 抖音 视频号 快手 公众号 朋友圈 打工人 内卷 躺平 性价比 平替 爆款 联名 加盟商
搜索框 输入框 对话框 评论区 直播间 进度条 时间轴 信息流 热搜 排行榜 折线图 柱状图 饼图 词云 弹窗 按钮 图标 首页
蜜雪冰城 名创优品 泡泡玛特 拼多多 瑞幸 库迪 喜茶 奈雪 霸王茶姬 元气森林 胖东来 海底捞 美团 饿了么 盒马 山姆 宜家 宁德时代 比亚迪 蔚来 小鹏
特斯拉 大疆 影石 宇树 英伟达 台积电 豆包 通义千问 文心一言 月之暗面 智谱 深度求索
""".split()
_known = None


def cutter():
    global _known
    if _known is None:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                import jieba
        except ImportError:
            _known = False
            return None
        jieba.setLogLevel(60)
        for word in WORDS:
            jieba.add_word(word)
        _known = jieba
    return _known or None
