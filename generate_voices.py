"""
张聃轩的奇妙冒险 - 高质量 AI 配音生成工具 v2.0
=============================================
支持多个 TTS 引擎，按音质排序推荐。

🎖 推荐方案（免费额度）：
  方案A: 火山引擎 TTS — 字节跳动，中文音质业界顶尖
         每月 100 万字符免费，注册即用
         角色音色丰富：少年/少女/御姐/大叔/萝莉等
         支持 SSML 调整语调和停顿

  方案B: Edge TTS — 微软免费，无需注册
         音质中等但足够用，即装即用

📦 安装：
  pip install edge-tts
  pip install volcengine-python-sdk  # 仅方案A需要

🔑 火山引擎 TTS 注册（5分钟）：
  1. 打开 https://console.volcengine.com/
  2. 手机号注册 → 实名认证
  3. 进入「语音技术」→「语音合成」→ 开通服务
  4. 右上角「访问控制」→「API密钥管理」→ 创建密钥
  5. 记下 Access Key ID 和 Secret Access Key
  6. 设置环境变量：
     set VOLC_ACCESS_KEY=你的AK
     set VOLC_SECRET_KEY=你的SK

🚀 使用方法：
  # 先试听所有角色
  python generate_voices.py --engine volc --preview

  # 生成全部配音
  python generate_voices.py --engine volc --all

  # 用 Edge TTS（无需API key）
  python generate_voices.py --engine edge --all
"""

import os, sys, json, hashlib, time, asyncio, subprocess, argparse, re
from pathlib import Path

# ============================================================
# 角色 × 音色映射
# ============================================================

# --- 火山引擎音色（推荐） ---
# 音色列表: https://www.volcengine.com/docs/6561/79820
VOLC_VOICES = {
    # 男主角
    '张聃轩': {
        'voice': 'BV001_streaming',  # 通用男声 - 少年音
        'speed_ratio': 1.0,
        'volume_ratio': 1.0,
        'pitch_ratio': 0.0,
    },
    # 女主们
    '聿景鹭': {
        'voice': 'BV405_streaming',  # 傲娇女声
        'speed_ratio': 1.05,
        'volume_ratio': 1.0,
        'pitch_ratio': 0.2,
    },
    '高梦抒': {
        'voice': 'BV009_streaming',  # 知性女声（低沉冷静）
        'speed_ratio': 0.9,
        'volume_ratio': 0.95,
        'pitch_ratio': -0.1,
    },
    '郭梓成': {
        'voice': 'BV700_streaming',  # 活泼少女
        'speed_ratio': 1.12,
        'volume_ratio': 1.05,
        'pitch_ratio': 0.3,
    },
    '任家熠': {
        'voice': 'BV406_streaming',  # 古风典雅女声
        'speed_ratio': 0.82,
        'volume_ratio': 1.0,
        'pitch_ratio': 0.1,
    },
    # 配角
    '秦破军': {
        'voice': 'BV002_streaming',  # 成熟男声（老者）
        'speed_ratio': 0.82,
        'volume_ratio': 0.9,
        'pitch_ratio': -0.3,
    },
    '陈浩': {
        'voice': 'BV007_streaming',  # 阳光男声（青年）
        'speed_ratio': 1.05,
        'volume_ratio': 1.0,
        'pitch_ratio': 0.05,
    },
    '数学老师': {
        'voice': 'BV002_streaming',  # 成熟男声
        'speed_ratio': 0.95,
        'volume_ratio': 0.9,
        'pitch_ratio': -0.1,
    },
    '暗影议员A': {
        'voice': 'BV002_streaming',
        'speed_ratio': 0.9,
        'volume_ratio': 0.85,
        'pitch_ratio': -0.15,
    },
    '暗影议员B': {
        'voice': 'BV002_streaming',
        'speed_ratio': 0.92,
        'volume_ratio': 0.85,
        'pitch_ratio': -0.12,
    },
    '暗影议员C': {
        'voice': 'BV002_streaming',
        'speed_ratio': 0.9,
        'volume_ratio': 0.85,
        'pitch_ratio': -0.15,
    },
    '暗影议长': {
        'voice': 'BV002_streaming',
        'speed_ratio': 0.82,
        'volume_ratio': 0.8,
        'pitch_ratio': -0.35,
    },
    '同学们': {
        'voice': 'BV700_streaming',  # 用活泼少女代表多人
        'speed_ratio': 1.05,
        'volume_ratio': 1.0,
        'pitch_ratio': 0.1,
    },
    '？？？': {
        'voice': 'BV002_streaming',
        'speed_ratio': 0.88,
        'volume_ratio': 0.8,
        'pitch_ratio': -0.25,
    },
    '旁白': {
        'voice': 'BV006_streaming',  # 专业播音男声
        'speed_ratio': 0.92,
        'volume_ratio': 1.0,
        'pitch_ratio': 0.0,
    },
}

# --- Edge TTS 音色（免费备选） ---
# 微软音色列表: edge-tts --list-voices
EDGE_VOICES = {
    '张聃轩':   {'voice': 'zh-CN-YunyeNeural',    'pitch': '-5Hz',  'rate': '+0%'},
    '聿景鹭':   {'voice': 'zh-CN-XiaochenNeural',  'pitch': '+12Hz', 'rate': '+5%'},
    '高梦抒':   {'voice': 'zh-CN-XiaomoNeural',    'pitch': '-10Hz', 'rate': '-10%'},
    '郭梓成':   {'voice': 'zh-CN-XiaoyiNeural',    'pitch': '+20Hz', 'rate': '+12%'},
    '任家熠':   {'voice': 'zh-CN-XiaoxuanNeural',  'pitch': '+5Hz',  'rate': '-15%'},
    '秦破军':   {'voice': 'zh-CN-YunxiaNeural',    'pitch': '-25Hz', 'rate': '-15%'},
    '陈浩':     {'voice': 'zh-CN-YunyangNeural',   'pitch': '+0Hz',  'rate': '+8%'},
    '数学老师':  {'voice': 'zh-CN-YunjianNeural',   'pitch': '-8Hz',  'rate': '-5%'},
    '暗影议员A': {'voice': 'zh-CN-YunzeNeural',     'pitch': '-12Hz', 'rate': '-5%'},
    '暗影议员B': {'voice': 'zh-CN-YunjianNeural',   'pitch': '-10Hz', 'rate': '-8%'},
    '暗影议员C': {'voice': 'zh-CN-YunzeNeural',     'pitch': '-15Hz', 'rate': '-5%'},
    '暗影议长':  {'voice': 'zh-CN-YunxiaNeural',    'pitch': '-30Hz', 'rate': '-18%'},
    '同学们':    {'voice': 'zh-CN-XiaoshuangNeural', 'pitch': '+10Hz', 'rate': '+5%'},
    '？？？':    {'voice': 'zh-CN-YunxiaNeural',     'pitch': '-20Hz', 'rate': '-10%'},
    '旁白':      {'voice': 'zh-CN-YunyangNeural',   'pitch': '+0Hz',  'rate': '-5%'},
}

# ============================================================
# 对话数据
# ============================================================
SCENES = {
    'ch1_classroom_1': [
        ('旁白', '天京市第一中学，下午第三节课。闷热的空气让整个教室弥漫着昏昏欲睡的气息。'),
        ('旁白', '窗外的夕阳把天空染成了橘红色。张聃轩托着腮，目光涣散地望着窗外的天际线。'),
        ('旁白', '作为一个没有觉醒任何异能的普通高三学生，他的日常就是——发呆、抄作业、被老师点名。'),
        ('数学老师', '张聃轩！'),
        ('旁白', '数学老师的声音像一盆冷水泼过来。张聃轩一个激灵站了起来。'),
        ('数学老师', '你来回答这道空间坐标变换的题目。'),
        ('张聃轩', '……啊，好的，老师。'),
        ('旁白', '张聃轩望向黑板，密密麻麻的公式让他本能地想要说"不会"。但就在这一瞬间——'),
        ('旁白', '他的瞳孔微微放大。那些抽象的坐标轴，在他眼中不再是枯燥的数学符号。'),
        ('旁白', '他看到了。看到了一条条金色的丝线，像蛛网一样覆盖着整个教室——那是空间本身的脉络。'),
        ('张聃轩', '这是什么……好美……'),
        ('旁白', '他的手不由自主地抬起来，指尖轻轻触碰到了一根常人看不见的金色丝线——'),
        ('旁白', '然后他下意识地，轻轻一拨。'),
        ('旁白', '——嗡！！'),
        ('旁白', '整个教室的空间像被投入石子的水面，泛起一圈圈肉眼可见的半透明涟漪。'),
        ('旁白', '黑板上的粉笔字开始扭曲、折叠。课桌在教室两端瞬间交换了位置。'),
        ('旁白', '窗户外的景象像故障的电视屏幕一样——撕裂、拼接、再撕裂。'),
        ('同学们', '啊啊啊啊啊——！！！'),
        ('旁白', '尖叫声四起。有人发现自己周围的空气在震动。有人脚下的地板变成了液态。'),
        ('旁白', '更有人惊恐地发现——自己在漂浮。整个人悬浮在半空中，像失去了重力。'),
        ('旁白', '张聃轩低头看着自己的双手。他的瞳孔不知何时变成了纯粹的银白色。'),
        ('旁白', '瞳孔深处，仿佛倒映着一个正在坍缩的微型宇宙——星辰在旋转、银河在流淌。'),
        ('旁白', '——轰！！！！'),
        ('旁白', '一道直径百米的银白色光柱从教学楼冲天而起，贯穿云霄。'),
    ],
    'ch1_sky': [
        ('旁白', '天京市上空，以光柱为中心，天空开始急速旋转。'),
        ('旁白', '一个覆盖整座城市的巨大漩涡在云层中撕开一道口子。'),
        ('旁白', '而漩涡的中心——是一片星空。不是在地球上能看到的星空。'),
        ('旁白', '无数陌生的星系在漩涡中旋转、碰撞、湮灭、重生。仿佛宇宙的某个角落被硬生生扯到了这座城市的头顶。'),
        ('旁白', '更诡异的是，漩涡中悬浮着无数镜面般的空间碎片。'),
        ('旁白', '有的碎片里映出远古恐龙的身影，有的映出来来的钢铁城市，有的映着从未在地球存在过的奇幻世界。'),
        ('旁白', '整个天京市，所有异能者同时停下了手中的一切，望向天空。'),
        ('旁白', '他们感到了一种——来自灵魂深处的战栗。'),
    ],
    'ch1_office': [
        ('旁白', '星辰学院。院长办公室。白发苍苍的院长秦破军正在批阅文件。'),
        ('旁白', '突然——啪！他手中的钢笔断成两截。墨水溅了一桌。'),
        ('旁白', '年逾七旬的秦破军是华夏仅有的三位SS级异能者之一。三十年来，从未有人见过他失态。'),
        ('旁白', '但此刻，他猛地站起身，撞翻了身后的椅子，三步冲到窗前。'),
        ('秦破军', '这个波动……空间系……不，是更纯粹的空间本源之力！'),
        ('旁白', '他拉开窗帘，那道银白色光柱映入眼帘。老人的眼中闪过一丝泪光。'),
        ('秦破军', '五十年了。从二十岁等到七十岁，整整五十年。终于等到了。'),
        ('秦破军', '空间系SSS。代号「虚空之主」。预言中的第七人，出现在天京了。'),
        ('旁白', '他按下桌上的红色按钮。瞬间，整个星辰学院的警报声响彻云霄。'),
    ],
    'ch1_underground': [
        ('旁白', '天京市地下深处。一间没有窗户的昏暗会议室里，七道全息投影围坐在圆桌前。'),
        ('暗影议员A', 'SSS级空间波动，已确认。位置在天京市第一中学教学楼三层。'),
        ('暗影议员B', '强度评级……超出测量仪上限。推测为初次觉醒爆发。'),
        ('暗影议员C', '必须在星辰学院之前控制住目标。SSS级的力量如果不能为我们所用——'),
        ('旁白', '会议室沉默了整整十秒。第七道投影——为首的那人——缓缓开口。'),
        ('暗影议长', '那就必须在他成长起来之前，毁掉。'),
        ('暗影议长', '启动「斩首计划」。派三名S级执行者。不惜代价。'),
    ],
    'ch1_corridor': [
        ('旁白', '天京市第一中学。教学楼走廊。人群在疯狂往外涌。'),
        ('旁白', '但有一个女生逆着人流，朝着震动传来的方向跑去。'),
        ('聿景鹭', '这股力量……不可能……'),
        ('旁白', '聿景鹭，A级冰系异能者。她是这所普通高中里为数不多的已觉醒者。'),
        ('旁白', '今天她本该去参加星辰学院的提前招生面试。'),
        ('旁白', '但此刻，她体内的冰系异能在哀鸣。A级在SSS级面前，就像烛火之于烈日。'),
        ('聿景鹭', '这个方向……是高三三班。张聃轩的班级？！'),
        ('聿景鹭', '不……不会吧？！张聃轩？！那个连体育课八百米都跑不动的张聃轩？！'),
        ('旁白', '她咬紧牙关，手中凝聚出一层薄冰护住自己，继续逆着人流冲向三楼。'),
    ],
    'ch1_rooftop': [
        ('旁白', '教学楼天台。一个少女站在围栏边缘，琥珀色的眼睛倒映着银色光柱。'),
        ('高梦抒', '目标确认。张聃轩，男，十八岁。此前无任何觉醒迹象。'),
        ('旁白', '高梦抒——暗影议会安插在第一中学的监视员。B级暗系异能者。'),
        ('旁白', '她在这里待了两年，监视每一个潜在的觉醒者。因为暗影议会早已推算到——第七位SSS级将在这所学校觉醒。'),
        ('高梦抒', '觉醒类型：空间系。评级——'),
        ('旁白', '她顿了顿。即使是训练有素的她，在说出那个等级时也感到了一丝陌生的情绪。'),
        ('高梦抒', 'SSS。'),
        ('旁白', '她从怀中取出一枚黑色的菱形晶体，对着它低声说了四个字。'),
        ('高梦抒', '请指示。'),
        ('旁白', '晶体微微发光。对面传来冰冷的回复。'),
        ('？？？', '保持监视。必要时——清除。'),
        ('旁白', '高梦抒收起晶体。风吹起她的发梢。她发现自己的手指在微微发抖。'),
        ('旁白', '不是恐惧。是某种她不愿承认的东西。'),
    ],
    'ch1_rampage': [
        ('旁白', '教学楼里，张聃轩的暴走还在持续。'),
        ('陈浩', '喂喂喂！老张？！你还好吗？！'),
        ('旁白', '陈浩是唯一一个没有逃跑的人。不是因为勇敢，而是双腿已经吓软了。'),
        ('旁白', '他亲眼看着张聃轩周身环绕着扭曲的空间乱流，银白色的瞳孔中没有任何人类该有的情感。'),
        ('旁白', '周围的桌椅被无形的力量碾碎成原子级别的尘埃。'),
        ('旁白', '下一瞬，尘埃重组——木椅变成了通透的水晶，黑板变成了透明的玻璃。'),
        ('旁白', '一本教科书在张聃轩手中翻开，每一页的内容都在无限折叠——一页纸里同时容纳了一千页的内容。'),
        ('张聃轩', '空间……折叠……'),
        ('旁白', '他的意识处于一种难以名状的状态——清晰地感知到周围的每一寸空间。'),
        ('旁白', '每一个原子的位置。每一次空气分子的振动。空间对他而言不再是距离。'),
        ('旁白', '而是一张可以随意揉捏的薄纸。只要他想，他可以一步从教室跨到月球。'),
        ('旁白', '但是——信息量太大了。'),
        ('旁白', '整栋楼的尖叫声。远处的警笛。天空中直升机的螺旋桨。'),
        ('旁白', '更远处，数十股强大的能量波动正在高速逼近——他能听到每一个声波在空间中的传播。'),
        ('张聃轩', '好吵！！！'),
        ('旁白', '失控的空间异能像海啸般向四面八方扩散。教室里出现了空间裂缝——'),
        ('旁白', '黑色的裂隙凭空出现，吞噬掉触及的一切。'),
        ('旁白', '一棵樱花树从裂缝中掉了出来。然后是半台自动贩卖机。然后是一块印着陌生文字的广告牌。'),
        ('旁白', '那是从地球另一端——某个远在千里之外的城市——被空间裂隙瞬间传送过来的。'),
        ('旁白', '眼看裂缝即将扩大到整栋教学楼——'),
        ('聿景鹭', '聃轩！！停下来！！！'),
        ('旁白', '聿景鹭冲进了教室。她双手凝聚出一面冰墙，勉强护住自己和她身后的陈浩。'),
        ('旁白', '但A级的冰系异能在SSS级面前几乎无法成型。冰墙在凝聚的瞬间就开始龟裂。'),
        ('聿景鹭', '张聃轩！你给我醒醒！！'),
    ],
    'ch1_choice_ylu': [
        ('张聃轩', '雨……薇……？'),
        ('旁白', '在聿景鹭的声音中，张聃轩的意识似乎找回了一丝清明。但空间裂缝仍在扩大。'),
        ('旁白', '他必须做出反应——'),
    ],
    'ch1_after_choice': [
        ('旁白', '就在这一瞬间——一道黑影从教室外的走廊掠过。'),
        ('旁白', '高梦抒的手中射出一道黑色能量——暗系异能的「意识干扰」。'),
        ('旁白', '精准地命中张聃轩的后脑。'),
        ('旁白', '张聃轩眼前的景象模糊了。世界在旋转。'),
        ('张聃轩', '你……是……'),
        ('旁白', '他甚至没来得及看清出手的人是谁，便失去了意识。'),
        ('旁白', '失控的空间异能失去了源头，迅速平息。银白色光柱缓缓消散。'),
        ('旁白', '天空中的漩涡也在几分钟后淡去，仿佛一切只是一场幻觉。'),
        ('旁白', '但整座城市——不，整个世界——都知道那不是幻觉。'),
    ],
    'ch1_gms_encounter': [
        ('旁白', '空间暴走平息后，人群开始慢慢回拢。在一片混乱中，张聃轩被抬上了担架。'),
        ('旁白', '走廊的拐角处，一个身影正静静地望着这一切——高梦抒。'),
        ('旁白', '她收起手中的暗系能量，准备悄然离开。但聿景鹭注意到了她。'),
        ('聿景鹭', '你……刚才是你出手的？是你让他停下来的？'),
        ('高梦抒', '我只是路过。'),
        ('旁白', '聿景鹭还来不及追问，高梦抒已经消失在了走廊的阴影中。'),
        ('旁白', '但聿景鹭记住了那双琥珀色的眼睛。那双眼睛里——藏着太多东西。'),
    ],
    'ch1_infirmary': [
        ('旁白', '星辰学院。特级医务室。三天后。'),
        ('旁白', '张聃轩缓缓睁开眼睛。刺眼的白光让他本能地眯起眼。'),
        ('张聃轩', '这里是……'),
        ('秦破军', '星辰学院。你已经睡了三天了。'),
        ('旁白', '张聃轩转过头。一个白发老人坐在床边，正笑呵呵地看着他。'),
        ('秦破军', '醒了就好。自我介绍一下——秦破军，星辰学院现任院长。'),
        ('秦破军', 'SSS级空间异能者，十七岁的张聃轩。'),
        ('秦破军', '你知不知道，在你觉醒之后的三天内，发生了什么？'),
        ('张聃轩', '……'),
        ('秦破军', '全球七大地震带同时监测到异常空间波动。国际空间站观测到你释放的能量扭曲了方圆三百公里的大气层。'),
        ('秦破军', '联合国紧急召开了三次闭门会议。十二个国家的异能组织都派了人赶往天京。'),
        ('秦破军', '而且——暗影议会已经派出了三名S级暗杀者来取你的命。'),
        ('张聃轩', 'S级？三名？'),
        ('秦破军', '怕了？放心，在星辰学院里，没人能动你一根头发。'),
        ('旁白', '老人从怀中取出一份文件，递到了张聃轩面前。'),
        ('秦破军', '张聃轩，欢迎来到真正的世界。星辰学院，欢迎你的加入。'),
        ('旁白', '封面上四个烫金大字——「入学通知书」。'),
    ],
    'ch1_gzc': [
        ('旁白', '病房的门被推开了。一个金发少女探进头来，湛蓝的眼睛里闪烁着纯粹的好奇。'),
        ('郭梓成', '爷爷！他就是那个SSS级的新生吗？'),
        ('秦破军', '梓成，让你在外面等着……'),
        ('郭梓成', '看起来也没有很厉害嘛～'),
        ('旁白', '她伸出手指戳了戳张聃轩的脸颊，像在研究什么新奇的小动物。'),
        ('张聃轩', '你是谁啊？！'),
        ('秦破军', '咳。这位是我的孙女，郭梓成。S级光系异能者。你们以后会是同学。'),
        ('郭梓成', '喂，张聃轩！听说你能折叠空间？'),
        ('郭梓成', '那你能帮我把作业本从宿舍瞬间传过来吗？我今天早上忘带了——'),
        ('旁白', '秦破军扶住了额头。张聃轩则被她这番脱线的请求弄得哭笑不得。'),
        ('郭梓成', '开个玩笑啦。'),
        ('郭梓成', '不过说真的——我很期待跟你交手看看。SSS对S，应该会很有趣吧？'),
        ('旁白', '她的笑容明亮得像是自带光芒——也许那确实是她光系异能的残留。'),
    ],
    'ch1_ryjy': [
        ('旁白', '星辰学院最深处——禁书库。'),
        ('旁白', '尘封千年的古籍陈列在石质书架上，空气中弥漫着古老羊皮纸和檀香混合的气味。'),
        ('旁白', '一本无人触碰的古籍突然自动翻开。泛黄的书页上浮现出一行发光的古老文字。'),
        ('旁白', '当虚空之主觉醒，时空之门的封印将松动。异界的守望者——时空间之女——将循着裂隙降临此世。'),
        ('旁白', '书页边缘的空间开始微微扭曲。空气像被投入石子的水面般泛起涟漪。'),
        ('旁白', '一只手从虚空中伸了出来。纤细、苍白，指尖泛着淡淡的星光。'),
        ('旁白', '一个身穿古风长裙的黑发少女，从空间的裂隙中悄然踏出。'),
        ('旁白', '裙摆轻拂过积满灰尘的石板地面。她抬起那双映着星辰的眼眸，望向远方。'),
        ('任家熠', '终于，找到了。'),
        ('任家熠', '这里的空气……与我们那个世界不同。但空间的味道是一样的。他的味道。'),
        ('旁白', '她的瞳孔深处闪烁着旋转的星云——和张聃轩觉醒时一模一样的光芒。'),
        ('任家熠', '千年之约，今日终至。虚空之主……'),
        ('任家熠', '你可还记得……我们在时间尽头许下的约定？'),
        ('旁白', '禁书库中，被她触碰过的每一本书都开始发光。'),
        ('旁白', '像是沉睡了千年的记忆，终于等到了被唤醒的时刻。'),
    ],
    'ch1_ending': [
        ('旁白', '张聃轩从病床上坐起来，望向窗外的天空。'),
        ('旁白', '天空重新恢复了平静的蓝色。但张聃轩知道——那只是假象。'),
        ('旁白', '他的瞳孔深处，银白色的光芒仍未完全消散。'),
        ('旁白', '他感受得到——空间在他的指尖流淌，像最温顺的水流，也像最狂暴的海啸。'),
        ('旁白', '只需要一个念头，他就能撕裂空间，跨越千里。'),
        ('旁白', '但力量越大，危险越大。'),
        ('旁白', '暗影议会的杀手在暗中潜伏。星辰学院既是庇护所，也是战场。'),
        ('旁白', '而在这座学院里等待他的——是严苛的训练、复杂的羁绊，以及一个跨越千年的秘密。'),
        ('旁白', '聿景鹭的青梅竹马之谊。高梦抒的暗中注视。'),
        ('旁白', '郭梓成的率真挑战。以及任家熠那个让人捉摸不透的约定。'),
        ('旁白', '「张聃轩的奇妙冒险」——现在，正式拉开帷幕。'),
        ('旁白', '——第一章·觉醒·天地异象·完——'),
    ],
}


# ============================================================
# TTS 引擎实现
# ============================================================

def hash_text(text):
    """短哈希用于文件名"""
    return abs(int(hashlib.md5(text.encode()).hexdigest()[:8], 16))


class VolcEngineTTS:
    """火山引擎 TTS — 中文音质最佳（每月免费100万字符）"""

    def __init__(self, access_key=None, secret_key=None):
        self.access_key = access_key or os.environ.get('VOLC_ACCESS_KEY')
        self.secret_key = secret_key or os.environ.get('VOLC_SECRET_KEY')
        if not self.access_key or not self.secret_key:
            raise RuntimeError(
                '请设置火山引擎密钥:\n'
                '  set VOLC_ACCESS_KEY=你的AK\n'
                '  set VOLC_SECRET_KEY=你的SK\n'
                '注册: https://console.volcengine.com/ → 语音技术 → 语音合成'
            )

    def get_config(self, speaker):
        return VOLC_VOICES.get(speaker, VOLC_VOICES['旁白'])

    async def synthesize(self, speaker, text, output_path):
        """调用火山引擎 TTS API"""
        try:
            from volcengine.tts import SpeechSynthesizer
        except ImportError:
            print('  ❌ 请安装: pip install volcengine-python-sdk')
            return False

        config = self.get_config(speaker)
        app_id = os.environ.get('VOLC_APP_ID', 'default')

        try:
            synthesizer = SpeechSynthesizer(
                app_id=app_id,
                token='',  # 使用 AK/SK 认证
                cluster='volcano_tts',
            )

            result = synthesizer.synthesize(
                text=text,
                voice_type=config['voice'],
                speed_ratio=config['speed_ratio'],
                volume_ratio=config['volume_ratio'],
                pitch_ratio=config['pitch_ratio'],
                format='mp3',
            )

            if result and len(result) > 0:
                with open(output_path, 'wb') as f:
                    f.write(result)
                return True
            return False
        except Exception as e:
            print(f'  ❌ 火山引擎 API 错误: {e}')
            return False


# ============================================================
# 情感检测（自动从文本推断情感，用于调整配音语气）
# ============================================================
def detect_emotion(speaker, text):
    """检测文本情感 → 返回 (emotion_tag, prosody_mod)"""
    t = text

    # 愤怒 / 大喊
    if re.search(r'混蛋|可恶|该死|滚|杀|灭|毁掉|不惜代价', t):
        return 'angry', {'rate': '+15%', 'pitch': '+10Hz', 'volume': 'loud'}
    if re.search(r'！！！|——！！！|啊啊啊', t):
        return 'angry', {'rate': '+12%', 'pitch': '+8Hz'}

    # 惊恐 / 紧张
    if re.search(r'不……不会|怎么可能|？！|\?!|不可能', t):
        return 'fearful', {'rate': '+10%', 'pitch': '+5Hz'}
    if re.search(r'危险|小心|快跑|快走|快出去', t):
        return 'fearful', {'rate': '+12%', 'pitch': '+3Hz'}

    # 悲伤 / 痛苦
    if re.search(r'好吵|好痛|控制不住|醒醒|不要|住手|对不起', t):
        return 'sad', {'rate': '-10%', 'pitch': '-5Hz'}
    if re.search(r'……$|^……', t) and len(t) < 20:
        return 'sad', {'rate': '-15%', 'pitch': '-8Hz'}

    # 兴奋 / 开心
    if re.search(r'哈哈|太好了|真棒|厉害|有趣|终于|等到了', t):
        return 'excited', {'rate': '+12%', 'pitch': '+8Hz'}
    if re.search(r'欢迎|加入|来吧|期待', t):
        return 'excited', {'rate': '+5%', 'pitch': '+3Hz'}

    # 温柔 / 神秘
    if re.search(r'找到了|终于|记得|约定|千年|味道', t) and speaker in ('任家熠',):
        return 'gentle', {'rate': '-8%', 'pitch': '-3Hz'}
    if re.search(r'醒了|放心|欢迎|加入|没人能', t) and speaker in ('秦破军',):
        return 'gentle', {'rate': '-5%', 'pitch': '-5Hz'}

    # 冷漠 / 压抑（高梦抒）
    if speaker in ('高梦抒', '暗影议长', '？？？'):
        return 'cold', {'rate': '-5%', 'pitch': '-8Hz'}

    # 紧张（陈浩吓傻）
    if speaker == '陈浩' and re.search(r'喂|老张|你.*吗|\?', t):
        return 'nervous', {'rate': '+8%', 'pitch': '+3Hz'}

    return 'neutral', {}


def build_ssml(speaker, text):
    """用 SSML 包装文本，让 Edge TTS 发出有感情的声音"""
    emotion, prosody = detect_emotion(speaker, text)

    # 清理文本中的括号说明
    clean = re.sub(r'[（(].*?[）)]', '', text)

    rate = prosody.get('rate', '+0%')
    pitch = prosody.get('pitch', '+0Hz')

    ssml = f'''<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="zh-CN">
    <prosody rate="{rate}" pitch="{pitch}">
        {clean}
    </prosody>
</speak>'''
    return ssml


class EdgeTTS:
    """Edge TTS — 支持 SSML 情感表达，免费"""

    def get_config(self, speaker):
        return EDGE_VOICES.get(speaker, EDGE_VOICES['旁白'])

    async def synthesize(self, speaker, text, output_path):
        config = self.get_config(speaker)
        emotion, _ = detect_emotion(speaker, text)

        # 用 SSML 让语音带感情
        ssml = build_ssml(speaker, text)

        cmd = [
            'edge-tts',
            '--voice', config['voice'],
            '--pitch', config['pitch'],
            '--rate', config['rate'],
            '--ssml', ssml,         # 用 SSML 替代纯文本
            '--write-media', output_path,
        ]
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await proc.communicate()
            if proc.returncode != 0:
                err = stderr.decode('utf-8', errors='replace')[:200]
                if err.strip():
                    print(f'  ❌ {err}')
                return False
            return os.path.exists(output_path) and os.path.getsize(output_path) > 0
        except FileNotFoundError:
            print('  ❌ 请安装 edge-tts: pip install edge-tts')
            return False
        except Exception as e:
            print(f'  ❌ {e}')
            return False


# ============================================================
# 主生成逻辑
# ============================================================

async def generate_all(engine, output_dir='voice', limit=None, force=False):
    """批量生成全部配音"""
    os.makedirs(output_dir, exist_ok=True)

    # 引擎初始化
    if engine.__class__.__name__ == 'VolcEngineTTS':
        engine_name = '火山引擎'
    else:
        engine_name = 'Edge TTS'

    # 筛掉旁白
    filtered_scenes = {}
    total_all = 0
    total_voice = 0
    for sk, dlgs in SCENES.items():
        voice_dlgs = [(s, t) for s, t in dlgs if s != '旁白']
        filtered_scenes[sk] = voice_dlgs
        total_all += len(dlgs)
        total_voice += len(voice_dlgs)

    print(f'\n{"="*55}')
    print(f'🎤 使用 {engine_name} 生成配音（旁白已跳过）')
    print(f'📊 {len(SCENES)} 个场景，共 {total_all} 条 → {total_voice} 条需配音')
    print(f'📁 输出: {os.path.abspath(output_dir)}/')
    print(f'{"="*55}')

    count = 0
    success = 0
    skipped = 0

    for scene_key, dialogues in filtered_scenes.items():
        if not dialogues:
            continue
        print(f'\n📖 {scene_key} ({len(dialogues)}条)')

        for i, (speaker, text) in enumerate(dialogues):
            if limit and count >= limit:
                print(f'\n⚠ 已达限制 {limit} 条')
                return success, count, skipped

            text_hash = hash_text(text)
            filename = f'{scene_key}_{text_hash}.mp3'
            filepath = os.path.join(output_dir, filename)

            count += 1

            if os.path.exists(filepath) and not force:
                skipped += 1
                continue

            # 进度
            pct = count / max(1, total_voice) * 100
            bar = '█' * int(pct / 2) + '░' * (50 - int(pct / 2))
            print(f'\r  [{bar}] {pct:.0f}% ({count}/{total_voice})', end='')

            # 显示当前
            emotion, _ = detect_emotion(speaker, text)
            emoji = {'angry':'😡','fearful':'😨','sad':'😢','excited':'🎉','gentle':'💫','cold':'❄️','nervous':'😰'}.get(emotion, '➡️')
            short = text[:40] + ('...' if len(text) > 40 else '')
            print(f'\n  🎤 [{speaker}] {emoji}{emotion} {short}')

            ok = await engine.synthesize(speaker, text, filepath)
            if ok:
                success += 1
                print(f'    ✅ {filename}')
            else:
                print(f'    ❌ 失败')

            await asyncio.sleep(0.15)  # 速率限制

    print(f'\n{"="*55}')
    print(f'✅ 完成！成功 {success}，跳过 {skipped}，总计 {count}')
    print(f'📁 {os.path.abspath(output_dir)}/')
    print(f'\n💡 将 voice/ 文件夹放入游戏目录即可。')
    return success, count, skipped


async def generate_preview(engine, output_dir='voice/preview'):
    """生成角色试听片段"""
    os.makedirs(output_dir, exist_ok=True)

    if engine.__class__.__name__ == 'VolcEngineTTS':
        engine_name = '火山引擎'
    else:
        engine_name = 'Edge TTS'

    previews = [
        ('张聃轩', '我是张聃轩。SSS级空间异能者。从今天起，我要保护好身边的每一个人。'),
        ('聿景鹭', '张聃轩！你给我醒醒！你要是敢出事，我绝对不会原谅你！'),
        ('高梦抒', '目标确认。张聃轩，评级SSS。请指示下一步行动。'),
        ('郭梓成', '哈哈，你就是那个把天都捅了个窟窿的新生？我是郭梓成，以后多多指教啦！'),
        ('任家熠', '千年之约，今日终至。虚空之主，你可还记得，我们在时间尽头许下的约定？'),
        ('秦破军', '空间系SSS，代号虚空之主。小子，你比你想象的要重要得多。'),
        ('陈浩', '老张！你终于醒了！你知不知道你差点把整栋教学楼给拆了？！'),
        ('旁白', '天京市第一中学，下午第三节课。一个普通的高中生，即将迎来他命运转折的时刻。'),
    ]

    print(f'\n🎬 生成角色试听 ({engine_name})...\n')
    for name, text in previews:
        filename = f'{name}.mp3'
        filepath = os.path.join(output_dir, filename)
        print(f'  🎤 [{name}]')
        ok = await engine.synthesize(name, text, filepath)
        if ok:
            print(f'    ✅ {filename}')
        else:
            print(f'    ❌ 失败')
        await asyncio.sleep(0.2)

    print(f'\n✅ 试听文件: {os.path.abspath(output_dir)}/')


# ============================================================
# CLI
# ============================================================

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='张聃轩的奇妙冒险 - AI配音生成 v2.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 火山引擎（最佳音质，需注册免费账号）
  python generate_voices.py --engine volc --preview
  python generate_voices.py --engine volc --all

  # Edge TTS（免费，无需注册）
  python generate_voices.py --engine edge --preview
  python generate_voices.py --engine edge --all

注册: https://console.volcengine.com/ → 语音技术 → 语音合成
每月免费100万字符，完全够用。
        """
    )
    parser.add_argument('--engine', choices=['volc', 'edge'], default='edge',
                        help='TTS引擎: volc=火山引擎(推荐) edge=微软(免费)')
    parser.add_argument('--preview', action='store_true', help='生成角色试听片段')
    parser.add_argument('--all', action='store_true', help='生成全部对话配音')
    parser.add_argument('--limit', type=int, help='限制生成条数')
    parser.add_argument('--output', default='voice', help='输出目录')
    parser.add_argument('--force', action='store_true', help='覆盖已有文件')
    args = parser.parse_args()

    # 选择引擎
    if args.engine == 'volc':
        try:
            engine = VolcEngineTTS()
        except RuntimeError as e:
            print(f'\n❌ {e}')
            print('\n改用 Edge TTS 备选方案...')
            engine = EdgeTTS()
    else:
        engine = EdgeTTS()

    if args.preview:
        asyncio.run(generate_preview(engine, args.output))
    elif args.all or args.limit:
        asyncio.run(generate_all(engine, args.output, args.limit, args.force))
    else:
        print(__doc__)
        parser.print_help()
