"""Automatic storyboard: a script → one beat per sentence (hat9.py quick / plan).

Each sentence is first read for what it SAYS — a number, a share, "from A to B", "not A but B", "people think A, in fact
B", "3 of these 10 shops", "188 then, 218 now", several figures, a cause, a list, a question — and gets the pictures made
for that, the real 3D scene first. Figures are read in digits and in Chinese numerals ("四万六千家店"), and a limit such as
"不得超过" always stays with its figure. Sentences that belong together share one page: years in a row ("1997 年，… 2007 年，…":
gates of a tunnel, or a chart when they are figures) and points ("第一，… 第二，… 第三，…"). A scene is only taken when the
sentence lasts long enough for it (LEAST); otherwise the quicker picture of the same idea is used. A sentence with none of
these alternates between a scene that carries its words and type that follows the voice. Two neighbours never share a
layout family, no scene is shown twice, full-frame slogans stay at a quarter of the beats: the storyboard passes this
repo's own film check (review.py) without hand work. It needs nothing but the text.

plan(text, aspect, seconds, three_d) -> the dict for video.json
  seconds: how long the recording is, when there is one already; without it the time is estimated from the text
  three_d: False leaves out the real 3D scenes (a machine without a graphics card renders them slowly)
A beat that needs time carries "least" (seconds) and "else" (the quicker picture): when a recording made later leaves the
sentence less time than that, or the scene has no room for the words, build.py shows the quicker one instead.
"""
import re

from h9 import fit

DIGITS = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_NUM = "零〇一二两三四五六七八九十百千点"
PEOPLE = "人|用户|网友|同学|老板|员工|学生|家长|客户|顾客|朋友|女生|男生|年轻人|创业者|博主"
WORDS_EN = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
            "twelve": 12, "twenty": 20, "hundred": 100}
PEOPLE_EN = r"of\s+(?:all\s+|the\s+|our\s+)?(?:people|users|students|workers|customers|founders|creators|teams|women|men|kids|parents)\b"
THINGS_EN = ("stores|shops|people|users|customers|followers|fans|readers|students|employees|countries|cities|orders|cups|copies|"
             "videos|views|pages|days|weeks|months|years|hours|minutes|dollars|times")
MEASURE = ("家店|门店|家|个人|个月|个小时|个字|个国家|个城市|个省|个|人次|人|元|块钱|块|杯|条|次|件|套|台|辆|部|单|页|小时|分钟|秒|平方公里|平方米|立方米|"
           "公里|厘米|毫米|米|公斤|斤|克|毫升|升|吨|种|根|张|只|行|款|位|名|天|周|岁|字|帧|首|篇|本|集|期|场|层|颗|粒|枚|支|瓶|箱|盒|趟|圈|票|度|"
           "分(?![钟之成析享])|年(?!代|级|轻|龄|度)")
SPAN = r"(?:年|个月|天|周|个?小时|分钟|岁)"                 # "30 天后，…": when it was, not the figure of the sentence
SIZES = {"长": "长度", "高": "高度", "宽": "宽度", "深": "深度", "厚": "厚度", "重": "重量"}
SIZED = r"楼?(长|高|宽|深|厚|重)的?([\u4e00-\u9fff]{1,8})$"
LIMIT = r"(?:不得?|不能|没有?|不会)(?:超过|低于|少于|高于|多于|到|足)$|不[到足]$|至[少多]$|最[多少]$"          # belongs to the figure after it
RESULT = r"拼成|加起来|合起来|一共|总共|合计|总计|落到|剩下|只剩|等于|凑成|变成|换来|算下来|到手"
WEAK = (r"(?:一共|总共|合计|总计|共计|加起来|现在|目前|如今|背后|平均|大概|(?:只|才)?(?:用|花)了?|突破了?|新加了?|多了|最后|结果|其中|里面|"
        r"外加|加上|另有|还有|(?:只|就)?是?一[个条张段份次]|从|(?<![涨降跌升达做卖开])到|在|把|以|共|却)+$")       # says nothing about what is counted
DONE = r"(?:(?:只|就|才|已经)?(?:登记|增加|加|新开|开|发布?|卖出?|做|写|上线|更新|生产|收到|获得|签|招|拍|录|剪|试|看|读|学|带|收录|卖|开|涨|出)了)$"
NO_THING = r"[按在是有都就能会要被把给让来去到出起守说讲做内外了]|一起|同时|正在|已经|全部"
LEADS = "是有吃喝买卖写做拍剪用学看聊说讲谈你我他会能给含叫和跟靠比练玩到了括"      # a list may begin after one of these: "早餐吃〔鸡蛋、牛奶、面包〕"
NOW = r"现在|如今|目前|今年|今天|眼下|后来|变成|变为|只剩|涨到|降到|跌到|掉到|到了"
HANGS = "所以|但|而|比|就|哪怕|因为|如果|后来|然后|其实|这样|只要|只有|才|却|也|还|再|又|于是|结果|最后|不过|虽然|即使"
SLOGAN = ["mask_up", "apple_blur", "blur_focus", "tracking", "flip3d"]
VOICE = ["karaoke_fill", "center_build", "word_ride", "stack_slam", "emphasis_cam"]
SLOGAN_SHARE = 0.25

# the seconds a scene needs from the first word to the cut (the "至少" of its card)
LEAST = {
    "slab_shatter": 3.95, "number_wheels": 3.05, "infinity_room": 3.65, "core_sample": 4.05, "silk_unveil": 3.25, "vault_open": 4.6,
    "snow_globe": 3.85, "domino_run": 4.05, "explode_view": 5.0, "monolith": 3.25, "sea_mirror": 3.65,
    "orb_tunnel": 3.5, "aurora_band": 3.05, "marble_flow": 3.4, "geo_drift": 3.4, "rising_dust": 3.4,
    "liquid_tubes": 4.05, "wind_poster": 2.55, "reeded_glass": 3.05, "silver_ribbon": 2.55, "text_ring_3d": 2.55, "shatter_swap": 2.55,
}
# its key moment falls on the word that says it: the seconds it needs before that moment, and after it
WINDOW = {
    "slab_shatter": (1.1, 1.9), "number_wheels": (1.3, 0.9), "infinity_room": (1.75, 1.9), "core_sample": (2.7, 1.3),
    "silk_unveil": (1.7, 1.2), "vault_open": (2.6, 1.4), "snow_globe": (2.6, 1.0), "domino_run": (2.6, 1.1),
    "monolith": (1.7, 1.3), "shatter_swap": (0.95, 0.7),
}
# the spoken sentence itself, word by word: under these seconds its camera has no time to show the whole line at the end
SHORTEST = {"word_ride": 2.2, "emphasis_cam": 3.0, "stack_slam": 2.0, "center_build": 1.8, "echo_words": 2.2}
TAIL = 1.2                                           # the last picture stays this long after the last word
LATE, EARLY = 0.5, 0.3                               # how far a picture may come after its word, and before it
WHEN = r"\d{4}\s*年|今年|去年|前年|明年|上个?月|这个?月|昨天|今天|第[一二三四]季度|年初|年底|月底"
PAUSE = r"[，；;：:]|(?<!\d),|,(?!\d{3}(?!\d))"               # between two clauses: "月岩、月壤和岩芯" is one
COMMA = r"(?:[，、；;]|(?<!\d),|,(?!\d{3}(?!\d)))"       # a pause; the comma inside 46,479 is none
# a year that begins a clause: 1997 年，… / 到了 2007 年底，… / In 1957, …
DATED = (r"(?:(?<=[，,、；;])|^|(?<=^[\u4e00-\u9fff]{2})|(?<=^[\u4e00-\u9fff]{3})|(?<=^[\u4e00-\u9fff]{4}))\s*(?:到了?|在|从|直到)?\s*"
         r"((?:1\d|20)\d\d)\s*年(?:\s*\d{1,2}\s*月)?(?:\s*\d{1,2}\s*[日号])?(?:[初底末]|年[初底末])?[，,、：:]?\s*"
         r"|(?:^|(?<=[,;]))\s*(?:and\s+)?in\s+((?:1\d|20)\d\d),?\s+")
# the marks of a list: 第一，… 第二点，… 第三个原因是 …; after a bare 第N one of COUNTED makes it a count ("第一次来", "第二天")
NTH = r"第([一二三四五六])(步|点|条|项|招|件事|个?原因|个?问题|个?好处|个(?=就?是))?(?:就是|是|[，,、：:])?"
COUNTED = r"[次个年天名位届代季层集章页世颗种级线批轮场部本份杯家眼时]"
IN_TURN = [r"首先|先(?![生进前锋])", r"其次|然后|接着|再(?!见|次)", r"再次|再者|然后|接着|最后|再(?!见)", r"然后|接着|最后|再(?!见)", r"然后|接着|最后", r"最后"]
IN_TURN_EN = [r"first(?:ly)?", r"second(?:ly)?|then|next|after that", r"third(?:ly)?|then|next|after that|finally|lastly",
              r"fourth|then|next|finally|lastly", r"fifth|then|finally|lastly", r"sixth|finally|lastly"]
REAL_3D = ["slab_shatter", "number_wheels", "infinity_room", "core_sample", "silk_unveil", "vault_open", "snow_globe",
           "domino_run", "explode_view", "monolith", "sea_mirror", "time_tunnel", "liquid_tubes"]
GROUNDS = ["orb_tunnel", "aurora_band", "geo_drift", "marble_flow", "rising_dust"]      # living backgrounds that carry a sentence
ROOM = {"monolith": 16, "sea_mirror": 8, "wind_poster": 24, "silver_ribbon": 24, "reeded_glass": 30, "center_build": 20}      # the longest sentence a scene takes
ROOM.update({name: 36 for name in GROUNDS})
KEPT = ["scene", "t", "d", "tr", "line", "src", "topic", "theme", "host", "caption_pos"]  # what a beat keeps when its picture is changed


# ---------------------------------------------------------------- numbers
def cn_value(text):
    """"九十" 90 · "一百二十" 120 · "一百二" 120 · "九十七点五" 97.5 · "12.5" 12.5; None when it is not a number"""
    text = text.replace(",", "").strip()
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return float(text)
    whole, _, rest = text.partition("点")
    total = 0
    digit = 0
    seen = False
    short = 0                                        # "一百二": the 二 stands for 二十
    for ch in whole:
        if ch in DIGITS:
            if digit:                                # "五一": two digits side by side are no number
                return None
            digit = DIGITS[ch]
            seen = True
            if digit == 0:
                short = 0
        elif ch in "十百千":
            size = {"十": 10, "百": 100, "千": 1000}[ch]
            if digit == 0:
                digit = 1
            total += digit * size
            digit = 0
            short = size // 10
            seen = True
        else:
            return None
    if not seen:
        return None
    value = float(total + digit * max(1, short))
    scale = 0.1
    for ch in rest:
        if ch not in DIGITS:
            return None
        value += DIGITS[ch] * scale
        scale /= 10
    return round(value, 6)


def cn_figure(text):
    """"四万六千" → ("4.6", "万") · "九十亿" → ("90", "亿") · "一百二十" → ("120", ""): how a page writes it; None when it is no number"""
    value = 0.0
    rest = text
    for sign, size in (("亿", 1e8), ("万", 1e4)):
        head, found, tail = rest.partition(sign)
        if not found:
            continue
        part = cn_value(head)
        if part is None:
            return None
        value += part * size
        rest = tail
        if len(rest) == 1 and rest in DIGITS:        # "三万五" is 35000
            value += DIGITS[rest] * size / 10
            rest = ""
    if rest:
        part = cn_value(rest)
        if part is None:
            return None
        value += part
    for sign, size in (("亿", 1e8), ("万", 1e4)):
        if value >= size and round(value / size, 2) * size == value:
            return tidy(round(value / size, 2)), sign
    if not value.is_integer():
        return tidy(value), ""
    return f"{int(value):,}", ""


def number_en(text):
    """"nine" 9 · "10" 10"""
    return WORDS_EN[text.lower()] if text.lower() in WORDS_EN else int(text)


def tidy(value):
    """90.0 → "90", 97.5 → "97.5" """
    return f"{value:g}" if value < 1e6 else str(int(value))


def share_of(sentence):
    """(per cent, the words that say it) for 百分之九十 · 90% · 九成 · 一半; None without one. Ranges ("三到五成") are left alone."""
    m = re.search(rf"百分之([{CN_NUM}]+|\d+(?:\.\d+)?)", sentence)
    if m:
        value = cn_value(m.group(1))
        return (value, m.group(0)) if value is not None else None
    m = re.search(r"(?<![\d.~\-–到至])(\d+(?:\.\d+)?)\s*[%％]", sentence)
    if m:
        return float(m.group(1)), m.group(0)
    m = re.search(r"(?<![到至一二两三四五六七八九])([一二三四五六七八九])成(?![为功本交立长人熟效绩员品])", sentence)
    if m:
        return DIGITS[m.group(1)] * 10.0, m.group(0)
    m = re.search(rf"(?:超过)?一半的?(?={PEOPLE})", sentence)
    if m:
        return 50.0, m.group(0)
    return None


COUNT = rf"(\d+(?:\.\d+)?|[{CN_NUM}]+)"
OF = r"(?:里面|里边|当中|之中|里|中)"
# "每 100 个中国人里，有 78 个在上网" · "十个人里有九个" · "10 家店里，只有 3 家能赚钱" · "3 个朋友，其中 2 个辞职了"
OUT_OF = (rf"(?:(每)|(?:这|那)|(?<![\d{CN_NUM}第]))\s*{COUNT}\s*(个月|{MEASURE}|天|年|位|名|种|支|本|场|篇|份|笔|道|门|盒|瓶|只|张|座|款)([^，。,、\d]{{0,8}}?)"
          rf"(?:({OF})\s*[，,]?|[，,]\s*(?:(其中)|(?=就?有)|(?=[^，。,、\d]{{0,6}}?\d[\d.]*\s*(?:元|块)))|(?=就有)|(?<=[个位名家条])(?=有))"
          rf"\s*((?:就|大约|大概|差不多|可能|至少|只|仅|却|也|会|平均|真正)*\s*(有)?([^，。,、\d{CN_NUM}]{{0,6}}?)(?:大约|大概|不到|将近|超过|约|近)?\s*{COUNT}\s*"
          rf"(个月|{MEASURE}|天|年|位|名|种|支|本|场|篇|份|笔|道|门|盒|瓶|只|张|座|款))")
COUNT_EN = "|".join(WORDS_EN)
OUT_OF_EN = rf"\b(\d+|{COUNT_EN})\s+(?:out\s+of|in|of)\s+(?:every\s+|the\s+|our\s+)?(\d+|{COUNT_EN})\b(?:\s+([a-z]+))?"
OF_EVERY_EN = rf"\b(?:out\s+of|of|for)\s+every\s+(\d+|{COUNT_EN})\s+([a-z]+)\b[^.,]*,?\s*(?:only\s+|about\s+|just\s+|around\s+)?(\d+|{COUNT_EN})\b"
TIMES_EN = r"(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)$"
ICONS = [(rf"人|{PEOPLE}|名|位|员工|司机|医生|老师|孩子|妈妈|爸爸|家庭|people|users?|students?|workers?|customers?|founders?|creators?|women|men|kids?|parents?|adults?|teens?|americans?|employees?|drivers?", "person"),
         (r"店|餐厅|商家|商户|公司|企业|品牌|shops?|stores?|restaurants?|companies|businesses|startups?|brands?", "store"),
         (r"杯|奶茶|咖啡|饮料|cups?|coffees?|drinks?", "cup"), (r"视频|短片|片子|直播|videos?|clips?|films?", "video"),
         (r"文章|论文|稿|邮件|合同|简历|页|书|篇|articles?|posts?|papers?|emails?|pages?|books?", "page"),
         (r"小时|分钟|钟头|hours?|minutes?", "clock"), (r"天|日|月|年|周|星期|days?|weeks?|months?|years?", "day"), (r"车|cars?|trips?|rides?", "car"), (r"手机|电话|phones?|calls?", "phone"),
         (r"房|楼|houses?|homes?|flats?|apartments?", "house"), (r"元|块|钱|dollars?|cents?", "coin"), (r"国家|城市|countries|cities", "globe")]


def out_of(sentence):
    """(part, whole, what is counted, the words that say the part) for "每 100 个中国人里，有 78 个在上网" · "十个人里有九个" ·
    "3 out of 10 shops"; None without one. Both numbers are said: neither of them is the figure on its own."""
    m = re.search(OUT_OF, sentence)
    if m:
        every, everything, measure, things, inside, among, said, there, gap, part, measured = m.groups()
        everything = cn_value(everything)
        part = cn_value(part)
        after = sentence[m.end():]
        same = measure[0] == measured[0] or {measure[0], measured[0]} <= set("个人位名")
        if gap and re.match(r"\s*\w", after):                  # "这 3 个月里，我写了 2 个剧本": two of something else
            same = False
        time = re.match(r"小时|钟头|星期|月", things)
        if time and measured[0] == "个" and not (measured + after.strip()).startswith("个" + time.group(0)):
            same = False
        if not (inside or among or every and (there or not after.strip(" ，。,.！!")) or there and not things):
            same = False
        if everything and part and same and part < everything:
            return part, everything, things or measure, said.strip()
    m = re.search(rf"(?<![\d{CN_NUM}])(\d+|[二三四五六七八九十])分之(\d+|[一二两三四五六七八九])(?:的\s*([^，。,、\d]{{1,6}}))?", sentence)
    if m:                                                  # "三分之二的用户"
        everything = cn_value(m.group(1))
        part = cn_value(m.group(2))
        if everything and part and part < everything:
            people = re.match(rf"(?:[\u4e00-\u9fff]{{0,3}}?)(?:{PEOPLE})", m.group(3) or "")
            return part, everything, people.group(0) if people else "", sentence[m.start():m.end(2)]
    m = re.search(OUT_OF_EN, sentence, re.I)
    if m and not re.match(TIMES_EN, m.group(3) or "", re.I):
        part = number_en(m.group(1))
        everything = number_en(m.group(2))
        if part < everything <= 100:
            return part, everything, m.group(3) or "", sentence[m.start():m.end(2)]
    m = re.search(OF_EVERY_EN, sentence, re.I)
    if m:
        everything = number_en(m.group(1))
        part = number_en(m.group(3))
        if part < everything <= 100:
            return part, everything, m.group(2), m.group(3)
    return None


def figures(sentence):
    """every figure of a sentence that counts something, in the order they are said: 4.6 万家店 · 46,479 家 · 四万六千家店 ·
    2 分 45 秒. Dates, 第 3, "10 点" and small numbers without a scale ("3 个人") are none. Each one: value (as text), unit, scale
    (万 / 亿), measure (家店), start, end, before, after (the words around it), written (its own words, for a cue), span (only
    how long it took, before the thing itself: "116 年快了 41 分钟")"""
    digits = r"(?<![\d.,~\-–到至])\d[\d,]*(?:\.\d+)?"
    chinese = rf"(?<![{CN_NUM}几数上成第万亿])[一二两三四五六七八九十][{CN_NUM}]*(?:[万亿][{CN_NUM}]+)?"
    found = []
    for m in re.finditer(rf"({digits}|{chinese})\s*(多)?\s*(万亿|[万亿])?\s*(多)?\s*(倍|{MEASURE})?", sentence):
        written, scale, measure = m.group(1).strip(","), m.group(3) or "", m.group(5) or ""
        before, after = sentence[:m.start()], sentence[m.end():]
        if not scale and not measure or re.search(r"[第前点]\s*$", before):
            continue
        shown = written
        if not written[0].isdigit():
            got = cn_figure(written + scale) if scale != "万亿" else None
            if got is None or measure == "倍" or re.match(r"千万|万一", sentence[m.start():]):
                continue
            shown, scale = got
        value = float(shown.replace(",", ""))
        two = re.match(r"(\d+)\s*(分钟?|个?小时|天|年)\s*(\d+)\s*(秒钟?|分钟?|个?小时|个月|天)", sentence[m.start():])
        if two:                                      # "2 分 45 秒"
            measure = two.group(2) + two.group(3) + two.group(4)
            after = sentence[m.start() + two.end():]
        if not scale and measure == "年" and value >= 1000:                   # a date
            continue
        if value < 10 and not scale and measure != "倍" and not two:
            continue
        more = "多" if m.group(2) or m.group(4) else ""
        long = re.match(rf"{SPAN}$", measure) is not None and not scale
        if long and re.match(r"\s*(?:以?[前后]|之[前后]|以来|来[，,]|那年|时[，,]|的时候)", after):              # "30 天后，…"
            continue
        opens = not re.search(r"\w", re.split(COMMA, before)[-1])
        if opens and re.match(r"[\u4e00-\u9fff]{0,3}?(?:里面|当中|里|中)\s*[，,]", after):                       # "10 个城市里，…": where, not how many
            continue
        end = len(sentence) - len(after)
        found.append({"value": shown, "unit": scale + more + measure, "scale": scale, "measure": measure,
                      "start": m.start(), "end": end, "before": before, "after": after,
                      "written": own_words(sentence, m.start(), written, end), "span": long and opens})
    return found


def own_words(sentence, start, written, end):
    """the words of a figure that point at it and at nothing said before it, for a cue: "一年赚了一亿" → "一亿", not "一" """
    text = bare(sentence)
    at = len(bare(sentence[:start]))
    for size in (len(bare(written)), len(bare(sentence[start:end]))):
        if text.find(text[at:at + size]) == at:
            return text[at:at + size]
    while text.find(text[at:at + size]) < at and at + size < len(text):
        size += 1
    return text[at:at + size]


def main_figure(found):
    """the figure a sentence is about: the result when it does a sum ("218 个，加上 25 种，拼成 243 个"), else the first
    one that is more than a stretch of time"""
    last = found[-1]
    if len(found) > 1 and re.search(RESULT, re.split(COMMA, last["before"])[-1]):
        return last
    for figure in found:
        if not figure["span"]:
            return figure
    return last


def number_of(sentence):
    """(value as text, unit, words before it, words after it, the value as it is written) for "4.6 万家店" · "46,479 家" ·
    "三倍"; None without one"""
    found = figures(sentence)
    if found:
        figure = main_figure(found)
        return figure["value"], figure["unit"], figure["before"], figure["after"], figure["written"]
    m = re.search(rf"(?<![到至{CN_NUM}])([{CN_NUM}]+)倍", sentence)
    if m:
        value = cn_value(m.group(1))
        if value and value > 1:                          # "多努力一倍" is a way of speaking, not a figure
            return tidy(value), "倍", sentence[:m.start()], sentence[m.end():], m.group(1)
    m = re.search(rf"(?<![\d.,])(\d[\d,]*(?:\.\d+)?)\s*(million|billion|thousand)?\s+({THINGS_EN})\b", sentence, re.I)
    if m:                                                # "it had 46,479 stores" · "3 million users"
        figure = m.group(1).strip(",")
        if m.group(2):
            return figure, m.group(2), sentence[:m.start()], sentence[m.end(2):], figure
        if float(figure.replace(",", "")) >= 10:
            return figure, m.group(3), sentence[:m.start()], sentence[m.end():], figure
    return None


# ---------------------------------------------------------------- text helpers
def sentences(text):
    parts = re.split(r"(?<=[。！？!?；;])\s*|(?<=[a-zA-Z0-9)]\.)\s+(?=[A-Z0-9\"“])|\n+", text.strip())
    return [p.strip() for p in parts if re.search(r"\w", p)]


def bare(sentence):
    return re.sub(r"[，。！？、；：,.!?;:\s…—\"“”‘’（）()《》]", "", sentence)


def trim(sentence):
    return sentence.strip("，。！？、；：,.!?;: \u3000")


def whole(value):
    """90.0 → 90 (a page would print "90.0"), 2.5 stays"""
    return int(value) if float(value).is_integer() else float(tidy(value))


def label(text, after=False, most=18):
    """a few words to stand by a number: the clause next to it (the one before the number, or the one after), without the
    的 / 是 / 有 that tied it to the figure. A limit stays: "每月不得超过" 36 小时"""
    parts = [x for x in re.split(PAUSE, text) if trim(x)]
    if not parts:
        return ""
    text = trim(parts[0] if after else parts[-1])
    if size_of(text) > most - 2:                     # a long one is cut at its 、 as well
        text = clauses(text)[0 if after else -1]
    text = re.sub(r"^(?:的|是|有|也|都|就|还|了|of\s+|the\s+)+", "", text)
    if after:                                        # "24 小时〔内〕给你做好"
        text = re.sub(r"^(?:以内|之内|以外|之外|里面|内|外|里)的?", "", text)
    if not re.search(LIMIT, text):
        text = re.sub(r"(?:只有|只占|大约|差不多|超过|将近|是|有|达到了?|约|近|的|里|中|却|就|也|都|还|已经|又|才)+$", "", text)
    text = re.sub(r"(?:^|\s+)(?:(?:it|they|we|he|she|there|that)\s+)?(?:has|had|have|is|are|was|were)(?:\s+(?:only|just|about|over|nearly|almost|around))?$",
                  "", text, flags=re.I)
    if len(text) <= most:
        return trim(text)
    if " " in text[:most] and text[most] != " ":
        return text[:most].rsplit(" ", 1)[0]
    return text[:most]


def thing_after(after):
    """(what is counted, does it say which size) when it stands right after the figure: "188 个〔效果〕，…" → 效果 ·
    "12 米长的霓虹灯管" → 霓虹灯管长度, True; ("", False) without it"""
    if not trim(after) or re.match(r"\s*[，,。；;：:！!？?、]", after):
        return "", False
    text = trim(re.split(r"[，,。；;：:！!？?、]", after.strip())[0])
    text = re.sub(r"^的", "", text).strip()
    m = re.match(SIZED, text)
    if m:
        of = "的" if len(m.group(2)) == 1 else ""
        return m.group(2) + of + SIZES[m.group(1)], True
    if size_of(text) > 6 or re.search(NO_THING, text) or re.match(r"(?:以|之)?[内里前后上下](?:下|面)?$|左右$", text):
        return "", False
    return text, False


def about(before, after, alone=False):
    """the words that say what a figure counts: "这个仓库 · 效果" for "这个仓库有 188 个效果". "一共" or "用了" alone says
    nothing: then the clause before it does ("人类登上月球，一共 12 个人" → 人类登上月球). alone: only its own clause"""
    cuts = [m.start() for m in re.finditer(COMMA if alone else PAUSE, before)]
    own = label(before[cuts[-1] + 1:]) if cuts else label(before)         # the figure's own clause
    earlier = label(before[:cuts[-1]]) if cuts else ""                     # the clause before that one
    thing, sized = thing_after(after)
    if sized:                                        # 霓虹灯管长度 says it all
        return thing
    limit = re.search(LIMIT, own) is not None
    if thing and size_of(re.sub(DONE, "", own)) >= 2:                      # "现在登记了 218 个效果"
        own = label(re.sub(DONE, "", own))
    strong = own if limit else label(re.sub(WEAK, "", own))
    m = re.search(r"(长|高|宽|深|厚|重)$", strong)
    if thing and m:                                  # "一座高 632 米的大楼" → 大楼高度
        return thing + SIZES[m.group(1)]
    if size_of(strong) >= 1.5:
        if thing and not limit and size_of(strong) + size_of(thing) <= 13:
            return f"{strong} · {thing}"
        plain = size_of(earlier) >= 3 and "倍" not in earlier and not figures(earlier)
        if size_of(strong) < 3 and plain and size_of(earlier) + size_of(strong) <= 13 and not alone:
            return f"{earlier}，{strong}"                                   # "一颗蚕茧只有一根丝，最长"
        return strong
    if thing:
        return thing
    if alone:
        return own or earlier
    rest = trim(re.sub(r"^\s*(?:以内|之内|内|里)\s*[，,]", "", after)) if not trim(before) else after       # "十天里，发了 5 版"
    if trim(rest) and not re.match(r"\s*[，,。；;：:！!？?、]", rest):
        rest = label(rest, after=True)
        if size_of(rest) >= 3:
            return rest
    else:
        rest = ""
    return earlier or own or rest


def wrap(sentence, n=10):
    """a sentence on one or two lines: "|" at the comma nearest its middle"""
    text = trim(sentence)
    if len(text) <= n:
        return text
    commas = [m.end() for m in re.finditer(COMMA, text) if 2 <= m.end() <= len(text) - 2]
    if not commas:
        return text
    cut = min(commas, key=lambda at: abs(at - len(text) / 2))
    first, second = trim(text[:cut]), text[cut:].strip()
    sizes = sorted([size_of(first), size_of(second)])
    if sizes[1] > max(12, sizes[0] * 2.5):
        return text                                  # no even halves: the page breaks the lines itself
    return first + "|" + second


def split_long(sentence, most=30):
    """a plain sentence that runs longer than about six seconds, cut at the comma nearest its middle"""
    if size_of(bare(sentence)) <= most:
        return [sentence]
    if read(sentence):
        return [sentence]
    commas = []
    for m in re.finditer(COMMA, sentence):
        before, after = bare(sentence[:m.end()]), bare(sentence[m.end():])
        if m.group(0) != "、" and size_of(before) >= 5 and size_of(after) >= 5:        # "In fact," is no beat of its own
            commas.append(m.end())
    if not commas:
        return [sentence]
    cut = min(commas, key=lambda at: abs(at - len(sentence) / 2))
    return split_long(sentence[:cut].strip(), most) + split_long(sentence[cut:].strip(), most)


def clauses(sentence):
    return [trim(x) for x in re.split(COMMA, trim(sentence)) if trim(x)]


def cut_bare(text, n):
    """the first `n` letters of a text without its punctuation and spaces"""
    return bare(text)[:n]


def size_of(text):
    """how much room a text takes, in Chinese characters (two Latin letters are about one)"""
    chinese = sum(1 for ch in text if ord(ch) >= 0x2E80)
    return chinese + (len(text) - chinese) / 2


def solid(text, wide=4, other=6):
    """fits the scenes that build their words as objects: up to 4 Chinese characters or 6 digits / letters"""
    chinese = sum(1 for ch in text if ord(ch) >= 0x2E80)
    return 0 < chinese + (len(text) - chinese) * wide / other <= wide


# ---------------------------------------------------------------- what a sentence says → its pictures, the best one first
def _swap(sentence):
    """"差别不在工具，在判断" → the wrong claim is a pane of glass, the right one breaks through it"""
    text = trim(sentence)
    m = re.match(r"(.*?)(不是|不在|不靠|不看|并非)([^，,。；;]{1,12})[，,]\s*((?:而|只|反而)?(?:是|在于|在|靠|看)([^，,。；;！!]{1,14}))$", text)
    if not m or len(m.group(1)) > 12:
        return []
    verb = {"不是": "是", "并非": "是", "不在": "在", "不靠": "靠", "不看": "看"}[m.group(2)]
    head = m.group(1) + verb if m.group(1) else ""          # the line as it reads once corrected: 差别在 [工具 → 判断]
    wrong = head + m.group(3)
    right = head + m.group(5)
    if len(right) > 12:
        right = m.group(5)
    beats = []
    if len(wrong) <= 16 and len(right) <= 12:
        beats.append({"fx": "slab_shatter", "wrong": wrong, "right": right, "cue": "@" + cut_bare(m.group(4), 4)})
    beats.append({"fx": "strike_fix", "text": f"{head}~~{m.group(3)}~~", "fix": m.group(5)})
    return beats


def _myth(sentence):
    """"很多人以为 A，其实 B" """
    text = trim(sentence)
    m = re.match(r"(?:很多人|大家|所有人|不少人|你|我们|我)?(?:都|还|一直|可能)*(?:以为|觉得|认为)(.{2,18}?)[，,]\s*(?:但|可|可是|但是)?(其实(.{2,22}))$", text)
    if not m:
        return []
    myth = trim(m.group(1))
    fact = trim(m.group(3))
    beats = []
    if len(myth) <= 16 and len(fact) <= 12:
        beats.append({"fx": "slab_shatter", "wrong": myth, "right": fact, "cue": "@" + cut_bare(m.group(2), 4)})
    beats.append({"fx": "myth_bust", "myth": myth, "fact": fact})
    return beats


def _cause(sentence):
    """"因为 A，所以 B" → the cause is pushed over and the last stone falls on the result"""
    m = re.match(r"(?:因为|只要)(.{2,9}?)[，,]\s*(?:所以|就|才)(.{2,13})$", trim(sentence))
    if not m:
        return []
    cause = trim(m.group(1))
    result = re.sub(r"^(?:就|才|会|能)+", "", trim(m.group(2)))
    if len(cause) > 8 or not 2 <= len(result) <= 12:
        return []
    return [{"fx": "domino_run", "chain": [cause], "result": result}]


def _change(sentence):
    """"从 1200 步到 3000 步" · "去年 188 个，现在 218 个" → the number changes and the change runs through a room of mirrors"""
    figure = r"(\d[\d,]*(?:\.\d+)?)\s*(万亿|[万亿])?\s*"
    m = re.search(rf"从\s*{figure}(倍|步|岁|分|%|％|{MEASURE})?\s*[，,]?\s*(?:一路|直接|慢慢|已经)?(?:涨|跌|降|升|增长|增加|增|减少|减|变|提高|提|做|走|掉|缩|扩)*(?:到|成|至)了?\s*{figure}(倍|步|岁|分|%|％|{MEASURE})?",
                  sentence)
    if m:
        old, scale, unit, new, scale2, unit2 = m.groups()
        if (scale or "") != (scale2 or "") and (scale or unit):
            return []                                # "从 9000 到 1.2 万": two scales, one counter cannot show both
        tail = (scale2 or "") + (unit2 or unit or "").replace("％", "%")
        head = label(sentence[:m.start()], most=14)
        said = own_words(sentence, m.start(4), new, m.end())
    else:
        got = _then_now(sentence)
        if got is None:
            return []
        old, new, tail, head, said = got
    if old.replace(",", "") == new.replace(",", ""):
        return []
    beats = [{"fx": "infinity_room", "from": old, "to": new, "unit": tail, "label": head, "cue": "@" + said}]
    beats.append({"fx": "shatter_swap", "from": old + tail, "to": new + tail, "label": head})
    beats.append({"fx": "odometer", "value": new, "unit": tail, "sub": head, "at": f"@{said}$"})      # where it stands now, never the old figure alone
    for beat in beats:
        for key in ("label", "sub"):
            if beat.get(key) == "":
                del beat[key]
    return beats


def _then_now(sentence):
    """(old, new, unit, what it counts, the words that say the new one) for "0.20 版有 188 个效果，现在登记了 218 个" · "1988 年占海冰的 26%，2013 年只剩 7%";
    None when the sentence does not say one thing twice, at two times"""
    text = trim(sentence)
    percent = []
    for m in re.finditer(r"(?<![\d.])(\d+(?:\.\d+)?)\s*[%％]", text):
        percent.append({"value": m.group(1), "unit": "%", "scale": "", "measure": "%", "before": text[:m.start()], "after": text[m.end():],
                        "written": own_words(text, m.start(), m.group(1), m.end())})
    counted = [figure for figure in figures(text) if figure["measure"] != "倍"]
    for found in (counted, percent):
        if len(found) != 2 or (counted and percent):
            continue
        first, second = found
        if first["scale"] != second["scale"] or first["measure"][:1] != second["measure"][:1] and first["measure"] and second["measure"]:
            continue
        clause = second["before"][len(first["before"]):]
        clause = re.split(COMMA, clause, maxsplit=1)[-1] if re.search(COMMA, clause) else ""        # the words of the second one
        years = re.findall(r"(?:1\d|20)\d\d\s*年?", first["before"]), re.findall(r"(?:1\d|20)\d\d\s*年?", clause)
        if not clause or not (years[0] and years[1] or re.match(rf"\s*(?:而|但|可|到)?\s*(?:{NOW})", clause)):
            continue
        things = thing_after(first["after"])[0], thing_after(second["after"])[0]
        if things[0] and things[1] and things[0] != things[1]:
            continue                                 # "去年开了 100 家店，今年关了 80 家厂"
        unit = max(first["unit"], second["unit"], key=len)
        head = about(first["before"], first["after"])
        head = trim(re.sub(rf"^(?:{WHEN}|\d[\d.]*\s*版|以前|之前|原来|过去|当初|当年|最早|最初|一开始|曾经|刚开始)\s*(?:· )?", "", head))
        return first["value"], second["value"], unit, head[:14], second["written"]
    return None


def parts_of(sentence, said):
    """(the part, what it is a part of) in "加盟费只占收入的 2.5%" · "收入里 97.5% 来自卖货"; None when the sentence does not say both"""
    figure = re.escape(said)
    m = re.match(rf"(.{{1,9}}?)[，,]?\s*(?:只|就|也|大约|约|将近|超过|已经)*占(?:了|到)?\s*(.{{0,9}}?)的?\s*(?:大约|约|将近|超过)?\s*{figure}", trim(sentence))
    if m and trim(m.group(1)):
        return trim(re.sub(r"[呢啊嘛吧呀的]+$", "", trim(m.group(1)))), re.sub(r"^(?:它们?|他们?|她们?|我们?|你们?|其)的?", "", trim(m.group(2)))
    m = re.match(rf"{figure}的?(.{{1,6}}?)(?:都在|都是|来自|在|是)(.{{1,8}})$", trim(sentence))
    if m:
        return trim(m.group(2)), trim(m.group(1))
    m = re.match(rf"(.{{1,9}}?)(?:里面|里|中|当中|的)[，,]?\s*(?:有|大约|约|将近|超过)*\s*{figure}\s*(?:都)?(?:来自于?|花在|靠|是)(.{{1,9}})$", trim(sentence))
    if m and trim(m.group(2)):
        return trim(m.group(2)), trim(m.group(1))
    return None


def on_figure(beat, written):
    """a scene that lands when its figure is said: as the figure starts, or else as it ends (a long figure takes a second
    or two to say, and a scene that needs a run-up is only ready by then)"""
    return [{**beat, "cue": "@" + written}, {**beat, "cue": f"@{written}$"}]


def _part(sentence):
    """"每 100 个中国人里，有 78 个在上网": as many figures as there are, and those that are meant light up"""
    got = out_of(sentence)
    if got is None:
        return []
    part, everything, things, said = got
    if everything != int(everything) or not 3 <= everything <= 1000:
        return []
    icon = next((name for words, name in ICONS if re.search(rf"(?:{words})$", things.strip(), re.I)), "box")
    share = part / everything * 100
    exact = 1 if round(share, 1) != round(share) and abs(share - round(share, 1)) < 1e-6 else 0            # 49.5 % keeps its half
    disc = {"fx": "phase_disc", "value": round(part / everything, 4), "dec": exact, "name": trim(sentence), "at": f"@{said}$", "caption": False}
    if not things or part != int(part) or icon == "coin":       # "收入的三分之一", "100 元里有 49.5 元": nothing to count out
        return [disc]
    offers = [{"fx": "icon_unit", "icon": icon, "total": int(everything), "value": int(part), "unit": f"/ {int(everything)}",
               "text": wrap(sentence), "at": f"@{said}$", "caption": False}]
    return offers + [disc]


def _share(sentence):
    got = share_of(sentence)
    if got is None:
        return []
    value, said = got
    if not 1 <= value <= 100:
        context = label(sentence.split(said)[0]) or label(sentence.split(said)[-1], after=True)
        return [{"fx": "odometer", "value": tidy(value), "unit": "%", "at": f"@{said}$", "sub": context}]
    after = sentence.split(said, 1)[1]
    if re.match(rf"\s*的?\s*(?:{PEOPLE}|{PEOPLE_EN})", after):
        total = 10 if value % 10 == 0 else 100
        return [{"fx": "icon_unit", "icon": "person", "total": total, "share": whole(value), "text": wrap(sentence), "caption": False}]
    beats = []
    named = parts_of(sentence, said)
    if named and value <= 99:
        part, everything = named
        core = {"fx": "core_sample", "items": [[part, whole(value)], ["其他", whole(round(100 - value, 4))]], "focus": part}
        if everything:
            core["label"] = everything
        beats += on_figure(core, said)
    caption = about(sentence.split(said)[0], after)
    beat = {"fx": "pour_fill", "value": whole(value), "unit": "%"}
    if caption:
        beat["caption"] = caption
    beats.append(beat)
    return beats


def _several(sentence):
    """"国内 93.3 亿，海外 66.7 亿" → side by side in a chart · "188 个效果，外加 17 种转场" → each figure big, as it is said"""
    found = [figure for figure in figures(sentence) if not figure["span"] and figure["measure"] != "倍"]
    if not 2 <= len(found) <= 5 or share_of(sentence):
        return []
    items = []
    end = 0
    for figure in found:
        name = about(sentence[end:figure["start"]], figure["after"], alone=True)
        if size_of(name) < 1 or size_of(name) > 14 or name in [item[0] for item in items]:
            return []
        items.append([name, figure["value"], figure["unit"]])
        end = figure["end"]
    offers = []
    scales = {(figure["scale"], figure["measure"][:1]) for figure in found}
    values = [float(figure["value"].replace(",", "")) for figure in found]
    names = [trim(re.sub(DONE, "", re.sub(rf"\s*(?:{WHEN})\s*", "", item[0]))) for item in items]       # "比亚迪 2024 年卖了" → 比亚迪
    if min(size_of(name) for name in names) < 1.5 or len(set(names)) < len(names):
        names = [item[0] for item in items]
    if len(scales) == 1 and max(size_of(name) for name in names) <= 8 and min(values) >= max(values) * 0.04:
        unit = max([figure["unit"] for figure in found], key=len)
        tubes = [{"label": name, "value": whole(value), "num": item[1], "show": item[1]} for name, item, value in zip(names, items, values)]
        offers.append({"fx": "liquid_tubes", "items": tubes, "unit": unit})
        offers.append({"fx": "bars", "items": [[name, whole(value)] for name, value in zip(names, values)], "unit": unit, "hl": values.index(max(values))})
        when = re.search(rf"(?:{WHEN})", sentence)
        if when:
            offers[0]["label"] = when.group(0)
    at = ["@" + figure["written"] for figure in found]
    m = re.search(rf"({RESULT})(?:了|是|为|到)?\s*(\d[\d,]*)$", trim(sentence))
    if m:                                            # "…，拼成 243"
        items.append([m.group(1), m.group(2), ""])
        at.append("@" + m.group(2))
    offers.append({"fx": "number_pages", "text": trim(sentence), "items": items, "at": at, "caption": False})
    return offers


def shorter(value, unit):
    """a figure that fits the scenes that build it as an object: "4.6万家", "4.6万+" for "四万六千多家店"; "" when it would
    only fit without the unit that gives it its meaning (21.5 公斤)"""
    offers = [value + unit, value + re.sub(r"(?<=家)店$|(?<=[万亿])(?:元|块钱|个)$", "", unit)]
    m = re.match(r"(万亿|[万亿])?多(?:家店|门店|家|个|元|块钱|人|次)?$", unit)
    if m:
        offers.append(value + (m.group(1) or "") + "+")
    for text in offers:
        if solid(text):
            return text
    return ""


def _number(sentence):
    got = number_of(sentence)
    if got is None:
        return []
    value, unit, before, after, written = got
    context = about(before, after)                   # what it counts
    for when in reversed(clauses(before)[:-1]):      # "2024 年底，蜜雪冰城有…": a figure is only true with its date
        if re.fullmatch(rf"(?:到|在|截至)?\s*(?:\d{{4}}\s*年?\s*[到至–-]\s*)?(?:{WHEN})[\d\s年月日号初底末到]*", when) and label(when) not in context and len(when) + len(context) <= 18:
            context = f"{when} · {context}"
            break
    named = context                                  # the same beside a figure that stands without its unit
    digits = value.replace(",", "")
    count = len(digits.replace(".", ""))
    if unit[:1].isascii() and unit[:1].isalpha():
        text = value + " " + unit
        scale = re.match(r"million|billion|thousand", unit)
        if not solid(text):
            text = value + " " + scale.group(0) if scale else value
            if not scale:                            # "46,479" alone: what they are stands in the words by it
                named = f"{context} · {unit}" if context else unit
        if not solid(text):
            text = ""
    else:
        text = shorter(value, unit)
    beats = []
    if text:
        for name in ("silk_unveil", "infinity_room", "snow_globe", "vault_open"):
            beats += on_figure({"fx": name, "text": text}, written)
    if 3 <= count <= 8 and len(digits.partition(".")[2]) <= 2 and size_of(unit) <= 6 and not re.search(r"\d", unit):
        wheels = {"fx": "number_wheels", "to": digits, "cue": f"@{written}$"}        # the last wheel clicks in as the figure has been said
        if unit:
            wheels["unit"] = unit
        beats.insert(0 if count > 3 else 2, wheels)
    beats.append({"fx": "odometer", "value": value, "unit": unit, "at": f"@{written}$"})
    if not named:
        return beats
    limit = re.search(LIMIT, context) is not None    # "每月不得超过" 36 小时: these words only make sense above the figure
    out = []
    for beat in beats:
        above = {"number_wheels": "title", "vault_open": "title", "silk_unveil": "label", "snow_globe": "label"}.get(beat["fx"])
        words = named if "text" in beat else context
        if beat["fx"] == "odometer":
            above = "title" if limit else "sub"
        if above and words:
            beat[above] = words
        elif limit:
            continue
        elif words and size_of(words) <= 14:
            beat["label"] = words
        out.append(beat)
    return out


def _nth(sentence):
    """the parts of a sentence around its marks 第一, 第二, 第三 …: [what stands before the first one, the first point, …];
    [] when they do not count up, or count something ("第一次来，第二次 …", "第一颗卫星 … 第一次登月")"""
    marks = list(re.finditer(NTH, sentence))
    if len(marks) < 3 or "".join(m.group(1) for m in marks) != "一二三四五六"[:len(marks)]:
        return []
    parts = [trim(sentence[:marks[0].start()])]
    for k in range(len(marks)):
        end = marks[k + 1].start() if k + 1 < len(marks) else len(sentence)
        point = trim(sentence[marks[k].end():end])
        if not marks[k].group(2) and re.match(COUNTED, point):
            return []
        parts.append(point)
    return parts


def _steps(sentence):
    parts = _nth(sentence)
    if parts:
        head, items = parts[0], [x for x in parts[1:] if x]
    else:
        m = re.match(r"(?:.*?[：:])?\s*先(.+?)[，,]\s*(?:再|然后)(.+?)[，,]\s*(?:最后|再|然后)(.+)$", trim(sentence))
        if not m:
            return []
        head, items = "", [trim(m.group(1)), trim(m.group(2)), trim(m.group(3))]
    if not 3 <= len(items) <= 6 or max(len(x) for x in items) > 18:
        return []
    beat = {"fx": "steps", "items": items}
    if head:
        beat["title"] = head
    return [beat]


def _list(sentence):
    text = trim(sentence)
    if re.match(r"从.+[，,]\s*(?:再)?到", text):       # "从炼铁炉，到玻璃大厅，隔了五十年": a way, not a list
        return []
    head, colon, tail = text.partition("：")
    if not colon:
        head, colon, tail = text.partition(":")
    items = clauses(tail if colon else text)
    listed = [part for part in re.split(r"[，,；;]", tail if colon else text) if part.count("、") >= 2]
    if len(listed) == 1:                             # "阿姆斯特朗、奥尔德林、柯林斯，都生于 1930 年"
        items = [trim(re.split("…", part)[0]) for part in listed[0].split("、") if trim(part)]
        m = re.match(r"(.{1,8}?)(?:分别是|是|包括|有)(.{1,14})$", items[0])
        if m and not colon:                          # "前三是上海、北京、浙江"
            head, colon, items[0] = m.group(1), "：", m.group(2)
        sizes = {len(part) for part in items[1:]}
        lead = len(items[0]) - min(sizes)
        if len(sizes) == 1 and max(sizes) <= 4 and lead >= 2 and not colon:      # "AI 能帮你写稿、配音、做图"
            if items[0][lead] == items[0][lead - 1]:                             # "聊聊钱"
                lead += 1
            if items[0][lead - 1] in LEADS:
                head, colon, items[0] = trim(items[0][:lead]), "：", items[0][lead:]
        m = re.match(r"(.{1,10})(?:以及|还有|[和与])(.{1,10})$", items[-1])
        if m and abs(len(m.group(1)) - len(items[0])) <= 2:
            items[-1:] = [m.group(1), m.group(2)]
    if not 3 <= len(items) <= 6 or max(len(x) for x in items) > 14:
        return []
    if not colon and len(listed) != 1:
        sizes = [len(x) for x in items]
        if max(sizes) - min(sizes) > 1 or any(re.match(HANGS, x) for x in items):
            return []
    beats = []
    if colon and re.search("层|部分|块|零件|组成|拆开|结构", head) and max(len(x) for x in items) <= 4:
        beats.append({"fx": "explode_view", "layers": items})
    beats.append({"fx": "list_stack", "items": [[x, ""] for x in items]})
    if colon and head:
        for beat in beats:
            beat["title"] = trim(clauses(head)[-1])
    return beats


def _question(sentence):
    text = trim(sentence)
    if not re.search(r"[？?]\s*$", sentence.strip()) or not 4 <= len(text) <= 24:
        return []
    if re.search(r"[\u4e00-\u9fff]", text):
        return [{"fx": "search_box", "query": text + "？", "caption": False}]
    return [{"fx": "search_box", "query": text + "?", "engine": "Search", "button": "Search", "caption": False}]


def _everyone(sentence):
    """"所有人都在用 AI" → the same sentence all round, turning"""
    text = trim(sentence)
    if re.match(r"(?:大家|所有人|人人|每个人|全网|满屏|满街|到处)(?:都|在)", text) and 5 <= len(text) <= 12 and not clauses(text)[1:]:
        return [{"fx": "text_ring_3d", "text": text, "caption": False}]
    return []


READERS = [_myth, _swap, _cause, _change, _part, _share, _several, _number, _steps, _list, _question, _everyone]
FIGURE = [_share, _several, _number]                 # one figure of the sentence: not when it says "78 of 100"


def read(sentence):
    """every picture the meaning of a sentence offers, the best one first; [] when it says none of these things"""
    out = []
    several = out_of(sentence) is not None
    readers = list(READERS)
    if re.search(r"[？?]\s*$", sentence):               # "马拉松为什么是 42.195 公里？"
        readers.remove(_question)
        readers.insert(readers.index(_several), _question)
    for reader in readers:
        if several and reader in FIGURE:
            continue
        if reader in (_share, _number) and out and out[0]["fx"] == "infinity_room":      # "从 5% 涨到 40%": both figures are shown already
            continue
        out += reader(sentence)
    return out


# ---------------------------------------------------------------- the storyboard
class _Line:
    """one sentence and when its words are said (estimated from the text)"""

    def __init__(self, text):
        from h9 import voicesync
        self.text = text
        self.letters = []                            # [letter, start, end] of everything that is spoken
        words = voicesync.estimate(text + " 一", lead=0.0)          # one word more: it starts after the pause of this sentence
        for word in words[:-1]:
            for letter in bare(word["w"]):
                self.letters.append([letter, word["s"], word["e"]])
        self.seconds = words[-1]["s"]                # up to the first word of the next sentence
        self.end = words[-2]["e"] if len(words) > 1 else 0.0           # up to its own last word

    def stretch(self, ratio):
        self.seconds *= ratio
        self.end *= ratio
        for letter in self.letters:
            letter[1] *= ratio
            letter[2] *= ratio

    def wait(self, seconds):
        """the film shows this line `seconds` before its first word"""
        self.seconds += seconds
        self.end += seconds
        for letter in self.letters:
            letter[1] += seconds
            letter[2] += seconds

    def said(self, cue):
        """the moment of a cue, "@词" (it starts) or "@词$" (it ends), in seconds from the start of the line; None: not in it"""
        words = bare(cue.strip("@$"))
        at = "".join(letter[0] for letter in self.letters).find(words)
        if at < 0 or not words:
            return None
        if cue.endswith("$"):
            return self.letters[at + len(words) - 1][2]
        return self.letters[at][1]


def spoken(said, seconds=None):
    """the sentences with their times. seconds: the length of the recording, when there is one: the estimates are
    stretched to it."""
    lines = [_Line(sentence) for sentence in said]
    if seconds:
        guess = sum(line.seconds for line in lines[:-1]) + lines[-1].end
        for line in lines:
            line.stretch(min(1.6, max(0.6, seconds / max(guess, 0.1))))
    lines[0].wait(0.35)                              # the film starts a little before the voice
    lines[-1].seconds = lines[-1].end + TAIL         # and ends a little after it
    return lines


class _Film:
    """what the storyboard has shown so far, and what the next beat may be"""

    def __init__(self, count, three_d):
        from h9 import forms
        self.family = forms.load_table()["fx"]
        self.count = count
        self.three_d = three_d
        self.shown = []
        self.slogans = max(1, int(count * SLOGAN_SHARE))            # how many full-frame slogans are left
        self.scenes = min(10, max(3, round(count * 0.45)))         # how many real 3D scenes are left
        self.grounds = max(1, round(count / 5))                    # how many living backgrounds are left
        self.turn = {"slogan": 0, "voice": 0}

    def kind(self):
        """the layout family of the beat before"""
        return self.family.get(self.shown[-1]) if self.shown else None

    def takes(self, beat, line, seconds):
        name = beat["fx"]
        if self.family.get(name) == self.kind():
            return False
        least = beat.get("least") or LEAST.get(name)
        if least and (name in self.shown or seconds < least):
            return False
        if seconds < SHORTEST.get(name, 0):
            return False
        words = beat.get("text") or line.text            # the word-by-word pages show the spoken sentence itself
        if name in ROOM and (fit.text_size(words) > ROOM[name] or fit.text_size(beat.get("title") or "") > 24):
            return False
        if name in REAL_3D:
            if not self.three_d or not self.scenes:
                return False
            if self.count > 4 and len(self.shown) > 1 and self.shown[-1] in REAL_3D and self.shown[-2] in REAL_3D:
                return False                          # after two heavy scenes something light
        if name in GROUNDS and not self.grounds:
            return False
        if name in WINDOW and not self.in_time(beat, line, seconds):
            return False
        return self.family.get(name) != "slogan" or self.slogans > 0

    def in_time(self, beat, line, seconds):
        """does its key moment fall on the word that says it"""
        cue = beat.get("cue") or beat.get("at")
        if cue is None and beat["fx"] == "monolith":
            cue = "@" + beat["text"].split("|")[-1]              # the light breaks through the last line
        moment = line.said(cue) if cue else None
        if moment is None:
            return False
        before, after = WINDOW[beat["fx"]]
        return before - moment <= LATE and moment - (seconds - after) <= EARLY

    def add(self, name):
        self.shown.append(name)
        if self.family.get(name) == "slogan":
            self.slogans -= 1
        if name in REAL_3D:
            self.scenes -= 1
        if name in GROUNDS:
            self.grounds -= 1

    def choose(self, offers, line, seconds=None, said=None):
        """the first offer that may stand here; a scene that needs time keeps the quicker picture as its "else".
        seconds, said: the time and the words of the beat when it holds more than this line"""
        seconds = seconds or line.seconds
        for k in range(len(offers)):
            if not self.takes(offers[k], line, seconds):
                continue
            beat = dict(offers[k])
            least = beat.get("least") or LEAST.get(beat["fx"])
            if least:
                beat["least"] = least
                if "else" not in beat:
                    beat["else"] = self.spare(offers[k + 1:], said or line.text)
            return beat
        return None

    def spare(self, offers, text):
        """the quicker picture for the same words: the next offer that needs no time of its own, else the words themselves"""
        for offer in offers:
            if offer["fx"] not in LEAST and not offer.get("least") and self.family.get(offer["fx"]) != self.kind():
                return offer
        if self.kind() != "voicetype":
            return {"fx": "karaoke_fill"}
        return {"fx": "handwrite", "lines": _note(text), "mark": "underline", "caption": False}


def plan(text, aspect="16:9", seconds=None, three_d=True):
    """one sentence → one beat (two short plain ones may share a scene); see the top of this file"""
    said = []
    for sentence in sentences(text):
        said += split_long(sentence)
    if not said:
        raise SystemExit("文案是空的：至少写一句话")
    film = _Film(len(said), three_d)
    lines = spoken(said, seconds)
    cues = start_words(said)
    beats = []
    i = 0
    while i < len(said):
        for several in (_history, _points):           # one page for several sentences
            beat, used = several(film, lines, cues, i)
            if beat is not None:
                break
        else:
            used = 1
            beat = film.choose(read(said[i]), lines[i])
        if beat is None:
            beat = _pair(film, lines, cues, i)
            if beat is not None:
                used = 2
        if beat is None:
            beat = film.choose(_plain(film, said, i), lines[i])
        if beat is None:
            beat = {"fx": "breather", "text": wrap(said[i]), "caption": False}
        film.add(beat["fx"])
        beats.append({"scene": "fx", "t": 0 if i == 0 else cues[i], **beat})
        i += used
    for k in range(1, len(beats)):
        beats[k]["tr"] = "hard"
    if len(beats) > 3:
        beats[len(beats) // 2]["tr"] = "zoomin"
    return {"meta": {"title": trim(said[0])[:12], "aspect": aspect, "tail": TAIL}, "beats": beats}


def spare_of(beat):
    """the beat with the picture of its "else" instead of its own; None when it has no "else" """
    if not beat.get("else"):
        return None
    out = {}
    for key in KEPT:
        if key in beat:
            out[key] = beat[key]
    out.update(beat["else"])
    return out


def quicker(beat, seconds):
    """the beat as it can be shown in `seconds`: itself, or the quicker picture in its "else" when its scene needs more
    ("least") than the recording leaves it"""
    if beat.get("else") and seconds < float(beat.get("least") or 0):
        return spare_of(beat)
    return beat


def as_built(video, timeline):
    """the storyboard as build.py made it (timeline = its timeline.json): a beat that got the picture in its "else" (too
    little time, or too many words for its scene) is that picture in the film, so the film check has to judge that one"""
    built = (timeline or {}).get("beats") or []
    beats = list(video.get("beats") or [])
    for i in range(min(len(beats), len(built))):
        spare = spare_of(beats[i])
        if spare and built[i].get("fx") == spare.get("fx"):
            beats[i] = spare
    return {**video, "beats": beats}


def start_words(said):
    """for every sentence its first words, as "@…" cues: four characters, more when the same four are said again between
    the sentence before and this one ("以前觉得很难 …，以前觉得很简单 …")"""
    whole = ""
    starts = []
    for sentence in said:
        starts.append(len(whole))
        whole += bare(sentence)
    out = []
    for i in range(len(said)):
        at = starts[i]
        if not re.search(r"[\u4e00-\u9fff]", said[i]):     # English: its first two words, not four letters
            first = [trim(word) for word in said[i].split()[:2]]
            out.append("@" + " ".join(first))
            continue
        size = len(bare(said[i]))
        since = starts[i - 1] + 1 if i else 0
        n = min(4, size)
        while n < size and whole.find(whole[at:at + n], since) < at:
            n += 1
        out.append("@" + whole[at:at + n])
    return out


def _point(sentence, k):
    """what the sentence that makes point number k (from 0) says: "第二，自建仓配" → 自建仓配; "" when it is no such sentence"""
    text = trim(sentence)
    m = re.match(NTH, text)
    if m:
        point = trim(text[m.end():])
        if m.group(1) != "一二三四五六"[k] or (not m.group(2) and re.match(COUNTED, point)):
            return ""
        return point
    m = re.match(rf"(?:{IN_TURN[k]})[，,、：:]?\s*(.+)$", text) or re.match(rf"(?:{IN_TURN_EN[k]})\b[,:]?\s+(.+)$", text, re.I)
    if not m:
        return ""
    return trim(m.group(1))


def _points(film, lines, cues, i):
    """"第一，…。第二，…。第三，…。" → (one page on which every point comes when it is said, how many sentences it holds).
    A point with a number or a contrast in it keeps a picture of its own, so then there is no such page"""
    items = []
    seconds = 0.0
    while len(items) < len(IN_TURN) and i + len(items) < len(lines):
        line = lines[i + len(items)]
        point = _point(line.text, len(items))
        if not point:
            break
        if size_of(point) > 18 or line.seconds > 4.5 or read(point):
            return None, 0
        items.append(point[0].upper() + point[1:])
        seconds += line.seconds
    if len(items) < 3 or seconds > 13:
        return None, 0
    said = "，".join(line.text for line in lines[i:i + len(items)])
    at = cues[i:i + len(items)]
    offers = [{"fx": "list_stack", "items": [[x, ""] for x in items], "at": at}, {"fx": "steps", "items": items, "at": at}]
    if re.match(r"第一步|首先|先|first", trim(lines[i].text), re.I):
        offers.reverse()
    return film.choose(offers, lines[i], seconds, said), len(items)


def _dated(sentence):
    """a sentence that tells one year after the other: [[1997, "他摆了一个刨冰摊"], …]; [] when any part of it has no year"""
    text = trim(sentence)
    marks = list(re.finditer(DATED, text, re.I))
    if not marks or size_of(text[:marks[0].start()]) > 8:              # "蜜雪冰城 1997 年创立，…": who it is about may come first
        return []
    rows = []
    for k in range(len(marks)):
        end = marks[k + 1].start() if k + 1 < len(marks) else len(text)
        event = trim(re.sub(r"^(?:的|是)", "", trim(text[marks[k].end():end])))
        if not event:
            return []
        rows.append([int(marks[k].group(1) or marks[k].group(2)), event])
    return rows


def _history(film, lines, cues, i):
    """years in a row, in one sentence or in several → (their page: gates of a tunnel, or a chart when they are all the same
    kind of figure; how many sentences it holds)"""
    rows = []
    moments = []                                      # when each year's words are said, from the start of the page
    seconds = 0.0
    used = 0
    while i + used < len(lines) and len(rows) < 8:
        line = lines[i + used]
        found = _dated(line.text)
        if not found or (rows and found[0][0] <= rows[-1][0]):
            break
        for year, event in found:
            at = line.said("@" + cut_bare(event, 4))
            moments.append(seconds + (at if at is not None else line.said("@" + str(year)) or 0.0))
            rows.append([year, event])
        seconds += line.seconds
        used += 1
    years = [row[0] for row in rows]
    if len(rows) < 3 or years != sorted(set(years)) or max(size_of(row[1]) for row in rows) > 18 or seconds > 16:
        return None, 0
    offers = _figures(rows)
    if not offers:
        gaps = [years[k + 1] - years[k] for k in range(len(years) - 1)]
        if (years[-1] - years[0]) / min(gaps) <= 90 and _gates_in_time(moments, seconds):
            gates = [{"year": year, "text": event} for year, event in rows]
            offers.append({"fx": "time_tunnel", "items": gates, "least": round(1.55 * len(rows) + 0.95, 2)})
        offers.append({"fx": "timeline", "items": [[str(year), event] for year, event in rows]})
    said = "，".join(line.text for line in lines[i:i + used])
    return film.choose(offers, lines[i], seconds, said), used


def _gates_in_time(moments, seconds):
    """the camera needs 1.55 s from gate to gate: does it reach every one about when its words are said"""
    count = len(moments)
    at = 0.0
    for k in range(count):
        first = 0.7 if k == 0 else at + 1.55
        at = max(first, min(moments[k], seconds - 1.0 - 1.55 * (count - 1 - k)))
        if at - moments[k] > 0.7 or moments[k] - at > 0.6:
            return False
    return seconds >= 1.55 * count + 0.95


def _figures(rows):
    """years whose events are all one kind of figure ("2019 年 100 家，2021 年 1000 家 …") → a chart; [] for real events"""
    items = []
    tubes = []
    units = set()
    for year, event in rows:
        m = re.match(r"(?:有|到|是|只有|达到了?|涨到|卖了|卖出|开了|开到|大约|约|超过)*\s*(\d[\d,]*(?:\.\d+)?)\s*([万亿]?)\s*([^\d，,。]{0,4}?)(?:了|左右)?$", event)
        if not m:
            return []
        value = float(m.group(1).replace(",", ""))
        items.append([str(year), int(value) if value.is_integer() else value])
        tubes.append({"label": str(year), "value": items[-1][1], "num": m.group(1), "show": m.group(1)})       # the figure as it is said
        units.add(m.group(2) + m.group(3).strip())
    values = [item[1] for item in items]
    if len(units) != 1 or min(values) <= 0:
        return []
    unit = units.pop()
    offers = [{"fx": "bars", "items": items, "unit": unit}]
    if len(items) <= 5 and min(values) >= max(values) * 0.04:
        offers.insert(0, {"fx": "liquid_tubes", "items": tubes, "unit": unit})
    return offers


def _pair(film, lines, cues, i):
    """two short plain sentences on one living background: the first is its headline, the second appears when it is said"""
    if i + 1 >= len(lines) or lines[i].seconds >= 3.4 or read(lines[i + 1].text):
        return None
    if _points(film, lines, cues, i + 1)[1] or _history(film, lines, cues, i + 1)[1]:          # the next one begins a page of its own
        return None
    first, second = trim(lines[i].text), trim(lines[i + 1].text)
    if not 3 <= size_of(first) <= 20 or not 3 <= size_of(second) <= 30:
        return None
    offers = []
    for name in GROUNDS:
        if name == "orb_tunnel":                      # the way there is the first sentence (as subtitles), the second is where it ends
            if lines[i].seconds >= 1.6:
                offers.append({"fx": name, "text": wrap(second), "at": cues[i + 1], "caption_until": cues[i + 1]})
        else:
            offers.append({"fx": name, "title": first, "text": wrap(second), "at": cues[i + 1], "caption": False})
    return film.choose(offers, lines[i], lines[i].seconds + lines[i + 1].seconds, first + "，" + second)


def _plain(film, said, i):
    """pictures for a sentence with no number, contrast, cause, list or question in it, the best one first"""
    sentence = said[i]
    text = trim(sentence)
    size = len(bare(sentence))
    last = i == len(said) - 1 and len(said) > 2
    chinese = re.search(r"[\u4e00-\u9fff]", text) is not None

    scenes = []                                       # the words stand in a scene of their own
    if last and size <= 8:
        scenes.append({"fx": "sea_mirror", "text": wrap(sentence, 5)})
    if size <= 16 and chinese and (i == 0 or last):
        scenes.append({"fx": "monolith", "text": wrap(sentence, 8)})
    for name in GROUNDS[1:]:
        if size_of(text) <= 32:
            scenes.append({"fx": name, "text": wrap(sentence)})
    if size_of(text) <= 24:                           # "at": the words are there a second after the cut, not when the scene has run half
        scenes.append({"fx": "wind_poster", "text": wrap(sentence), "at": 1.0})
        scenes.append({"fx": "silver_ribbon", "text": wrap(sentence), "at": 1.5})
    if size_of(text) <= 30:
        scenes.append({"fx": "reeded_glass", "text": wrap(sentence), "at": 1.0})
    if size <= 16 and chinese and i and not last:
        scenes.append({"fx": "monolith", "text": wrap(sentence, 8)})

    if i == 0 and size_of(text) <= 12:                # a short first sentence: a picture that is complete within two seconds, not a page of type
        poster = {"fx": "wind_poster", "text": wrap(sentence), "at": 0.3, "least": 1.3}
        ribbon = {"fx": "silver_ribbon", "text": wrap(sentence), "at": 0.3, "least": 1.9}
        ribbon["else"] = {"fx": "wind_poster", "text": wrap(sentence), "at": 0.3, "caption": False}      # read faster than planned: the poster hangs there at once
        opening = [poster, ribbon] if size % 2 == 0 else [ribbon, poster]
        scenes += opening

    voice = []                                        # the spoken sentence itself, word by word
    for k in range(len(VOICE)):
        name = VOICE[(film.turn["voice"] + k) % len(VOICE)]
        if name != "stack_slam" or len(clauses(sentence)) > 1:
            voice.append({"fx": name})
    if last:
        voice.insert(0, {"fx": "echo_words"})         # the closing line, word by word out of the voice

    quick = []                                        # one short page
    if i == 0:
        quick.append({"fx": "pop", "text": text} if size <= 10 else {"fx": "mask_up", "text": wrap(sentence)})
    for k in range(len(SLOGAN)):
        name = SLOGAN[(film.turn["slogan"] + k) % len(SLOGAN)]
        quick.append({"fx": name, "text": wrap(sentence)})
    note = [{"fx": "handwrite", "lines": _note(sentence), "mark": "underline"}] if size >= 5 else []
    calm = [{"fx": "breather", "text": wrap(sentence)}]

    if i == 0:
        offers = scenes + quick + voice
    elif film.kind() == "voicetype" or size <= 3:
        pages = quick + note if "handwrite" in film.shown[-6:] else note + quick
        offers = scenes + pages + calm + voice
    elif last:
        offers = scenes[:2] + voice + scenes[2:] + note + calm
    else:
        offers = voice + scenes + note + calm
    for beat in offers:
        if film.family.get(beat["fx"]) != "voicetype":
            beat["caption"] = False                   # the sentence itself is the picture: no second copy under it
    film.turn["voice"] += 1
    film.turn["slogan"] += 1
    return offers


def _note(sentence):
    """the lines of a hand-written note, clause by clause, a long clause over several lines; the last clause, what the
    sentence comes to, is underlined"""
    parts = clauses(sentence)
    lines = []
    for k in range(len(parts)):
        broken = fit.fit_text(parts[k], 1100, 9000, 100, 100, lh=1.3, max_lines=6).lines       # 11 glyphs to a line
        for line in broken:
            line = line.strip()
            lines.append(f"*{line}*" if k == len(parts) - 1 and len(parts) > 1 else line)
    return lines[:7]
