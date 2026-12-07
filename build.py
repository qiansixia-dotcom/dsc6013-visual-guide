import hashlib
import json
import math
import re
from pathlib import Path
from statistics import NormalDist

from pypdf import PdfReader
from knowledge import attach_knowledge
from visuals import attach_visuals
from plain_language import attach_plain_language
from question_walkthroughs import attach_walkthroughs
from detailed_calculations import attach_details
from learning_context import attach_learning_context
from math_notation import attach_math_notation


ROOT = Path(__file__).resolve().parent
QUESTIONS = []
GROUPS = [
    ['现金流与定价', '每笔未来的钱，今天值多少？', 'cash flow → discount → price'],
    ['久期', '价格为什么对利率敏感？', 'present value → weight → time'],
    ['凸性', '直线漏掉的弯曲是什么？', 'slope → curvature → correction'],
    ['VaR 与压力测试', '风险会吃掉多少权益？', 'exposure → volatility → tail loss'],
    ['RAROC 审批', '赚的钱，够不够补偿风险资本？', 'income → expected loss → capital'],
    ['评级迁移与信用定价', '概率、贴现和计量世界如何连接？', 'default → forward rate → valuation'],
]


def bond(yield_rate, face=100, coupon=.06, years=3, frequency=2):
    count = years * frequency
    return sum((face * coupon / frequency + (face if period == count else 0)) /
               (1 + yield_rate / frequency) ** period for period in range(1, count + 1))


def bisect(function, target, lower=0, upper=.5):
    for iteration in range(100):
        midpoint = (lower + upper) / 2
        if function(midpoint) > target:
            lower = midpoint
        else:
            upper = midpoint
    return (lower + upper) / 2


def line(title, x, series, xlabel, ylabel):
    return {'type': 'line', 'title': title, 'x': x, 'series': [{'name': name, 'values': values} for name, values in series], 'xlabel': xlabel, 'ylabel': ylabel}


def bars(title, labels, values, unit, colors=None):
    return {'type': 'bars', 'title': title, 'labels': labels, 'values': values, 'unit': unit, 'colors': colors}


def flow(title, nodes):
    return {'type': 'flow', 'title': title, 'nodes': nodes}


def add(identifier, title, prompt, intuition, formula, steps, result, pitfall, chart, read, check, answer, table=None, assumption=''):
    QUESTIONS.append(dict(id=identifier, group=int(identifier[1]), title=title, prompt=prompt,
                          intuition=intuition, formula=formula, steps=steps, result=result,
                          pitfall=pitfall, chart=chart, read=read, check=check, answer=answer,
                          table=table, assumption=assumption))


p0 = bond(.05)
times = [period / 2 for period in range(1, 7)]
cash = [3] * 5 + [103]
discount = [(1.025) ** (-period) for period in range(1, 7)]
present = [amount * factor for amount, factor in zip(cash, discount)]
weights = [value / p0 for value in present]
mac = sum(time * weight for time, weight in zip(times, weights))
duration = mac / 1.025
convexity = sum(period * (period + 1) * amount / 4 / 1.025 ** (period + 2)
                for period, amount in enumerate(cash, 1)) / p0
rate_axis = [index / 1000 for index in range(0, 351)]
rate_percent = [value * 100 for value in rate_axis]
price_series = [bond(value) for value in rate_axis]
tangent = [p0 * (1 - duration * (value - .05)) for value in rate_axis]

annual = bond(.08, 1000, .10, 3, 1)
zero = 1000 / 1.08 ** 3
quarterly = bond(.08, 1000, .10, 3, 4)
quarterly_effective = sum((25 + (1000 if period == 12 else 0)) / 1.08 ** (period / 4) for period in range(1, 13))
continuous = sum(amount * math.exp(-.08 * time) for time, amount in zip([1, 2, 3], [100, 100, 1100]))
stepup = sum(amount / 1.08 ** time for time, amount in zip([1, 2, 3], [60, 80, 1120]))
ytm = bisect(lambda value: bond(value, 1000, .06, 3, 1), 950)
add('Q1-1', '把三笔未来的钱搬回今天', '面值 $1,000，3 年到期，年票息 10%，YTM 8%，每年付息，求价格。',
    '债券不是“最后拿回 1,000”这么简单。你还会提前收到两笔利息；每笔钱都必须折回今天，再相加。',
    'P = 100/1.08 + 100/1.08² + 1,100/1.08³',
    ['年票息 = 1,000 × 10% = $100。', '第 1、2 年各收 $100；第 3 年收 $100 利息 + $1,000 本金。', '逐笔除以 (1+8%)ᵗ，然后加总；不要把所有现金流都当作第 3 年收到。'],
    f'价格 ${annual:,.4f}，高于面值，是溢价债券。', '票息率决定“收到多少”；YTM 决定“怎么折现”，两者不能互换。',
    bars('未来现金流与今天现值', ['第1年：100', '第2年：100', '第3年：1,100'], [100/1.08, 100/1.08**2,1100/1.08**3], '美元现值'),
    '柱子是现值，不是未折现现金流。三根柱子相加就是价格；票息率高于收益率，所以高于面值。', '如果 YTM 上升，这三笔现值会一起变大还是变小？', '一起变小，因为每笔现金流的折现分母变大。')
add('Q1-2', '零息债：只有最后一笔钱', '同样面值、期限与 YTM，但没有中间票息，求价格。',
    '把中间两次收息和最后一次利息都拿掉，只留下 3 年后的本金。', 'P = 1,000/(1.08)³',
    ['零息不等于零收益：收益来自折价买入，到期按面值收回。', '唯一现金流在 t=3，金额 $1,000。', '用同样 8% 年收益率折现 3 年。'], f'价格 ${zero:,.4f}。',
    '不能把“票息为零”误当成“YTM 为零”。', bars('同样期限、同样YTM，现金流不同', ['零息债', '10%票息债'], [zero,annual], '美元价格'),
    '同一个折现标准下，有更多正现金流的付息债更贵。', '这只零息债的 Macaulay 久期是多少年？', '3 年。所有现值权重都集中在到期日。')
add('Q1-3', '季度付息：先统一“每期”', '10% 年票息改为季度支付，求价格并与年付息比较。',
    '先画出 12 个季度：每期金额、每期收益率、期数必须用同一个时间单位。', 'CF = 25；r = 8%/4 = 2%；n = 12；P = Σ CFₖ/(1.02)ᵏ',
    ['每季度票息 1,000 × 10%/4 = $25；共 12 期。', '主计算将 8% 视为按季度复利的名义年 YTM，因此每季为 2%。', '最后一期收 $1,025；其余每期 $25，逐期折现。'],
    f'名义年利率口径：${quarterly:,.4f}，比年付息高 ${quarterly-annual:.4f}。',
    '不能年利率除 4，却仍然只折现 3 期。比较频率时还要说明利率报价口径。',
    bars('付息频率与利率口径', ['年付息8%', '季付息：名义8%', '季付息：有效年8%'], [annual,quarterly,quarterly_effective], '美元价格'),
    '右边两根柱子不是两个都应交的唯一答案，而是两种不同报价解释。改变复利约定，也会改变贴现。',
    '如果 8% 明确是有效年收益率，每季收益率应如何换算？', '(1.08)^(1/4)−1，而不是 8%/4。',
    assumption=f'题目未明确名义/有效年收益率。主结果按名义年率；若固定有效年收益率 8%，价格为 ${quarterly_effective:,.4f}。')
add('Q1-4', '连续复利：换一把折现尺', '保留每年 $100 的票息，改用连续复利 r=8%，求价格。',
    '现金流没有变，变化的只是“搬回今天”的规则。', 'P = 100e⁻⁰·⁰⁸ + 100e⁻⁰·¹⁶ + 1,100e⁻⁰·²⁴',
    ['沿用第 1、2、3 年的 $100、$100、$1,100。', '连续复利折现因子是 e^(−rt)，不再是 (1+r)^(−t)。', '连续 8% 对应有效年利率 e^0.08−1 ≈ 8.3287%，高于年复利 8%。'],
    f'价格 ${continuous:,.4f}。', '题目只是利率连续复利，并不是每时每刻连续付息。',
    line('同写8%，折现因子并不相同', [0,1,2,3], [('年复利8%', [1/1.08**time for time in [0,1,2,3]]),('连续复利8%', [math.exp(-.08*time) for time in [0,1,2,3]])], '时间（年）', '折现因子DF'),
    '连续 8% 的折现因子稍低，因此同样现金流的现值稍低；不是连续付息造成的。', '连续复利时，3年后的1元现在值多少钱？', f'e^(−0.08×3) = {math.exp(-.24):.6f} 元。')
add('Q1-5', '阶梯票息：每年分开算', '第 1/2/3 年票息率为 6%/8%/12%，YTM 8%，本金年末归还。',
    '这不是等额年金：每年的“包裹”大小不同，不能套固定票息的简式。', 'P = 60/1.08 + 80/1.08² + 1,120/1.08³',
    ['逐年得到票息 $60、$80、$120。', '第 3 年把本金并进去，末笔现金流为 $1,120。', '每笔用各自的时间指数折现，然后求和。'], f'价格 ${stepup:,.4f}。',
    '把 6%、8%、12% 求平均再当固定票息，会丢掉现金流发生时间的信息。',
    bars('三年现金流的现值', ['第1年：60','第2年：80','第3年：1,120'], [60/1.08,80/1.08**2,1120/1.08**3], '美元现值'),
    '后期票息更高，但后期的钱折现也更久；金额和时间必须一起考虑。', '最后一年为什么不是只填120？', '因为同一时点还归还面值1,000，合计1,120。')
inverse_x = [value/1000 for value in range(1,151)]
add('Q1-6', '反过来找利率：让价格对上950', '面值 $1,000，年息 6%，3 年到期，市场价 $950，求 YTM。',
    '现金流和价格已知，未知的是折现率。图上找价格曲线与 $950 水平线的交点。', '950 = 60/(1+y) + 60/(1+y)² + 1,060/(1+y)³',
    ['建立价格函数，保持票息 $60 不变。', '若算出价格大于950，试更高收益率；若低于950，试更低收益率。', '二分求根；BA II Plus 可设 N=3、PV=−950、PMT=60、FV=1,000，P/Y=C/Y=1，求 I/Y。'],
    f'YTM = {ytm*100:.6f}%（年复利）。', '计算器现金流要有相反符号；价格950不是面值，票息仍按面值计算。',
    line('寻找价格等于950的交点', [value*100 for value in inverse_x], [('债券价格',[bond(value,1000,.06,3,1) for value in inverse_x]),('市场价950',[950]*len(inverse_x))], 'YTM（%）','价格（美元）'),
    '折价债的收益率高于票息率6%；交点在7.94%左右。', '如果价格从950涨到1,000，YTM会趋近哪个数？', '6%，票息率；在付息日口径下平价对应票息率等于YTM。')

cf_table = [['时间（年）','CF','DF','PV','现值权重（%）']] + [[f'{time:.1f}',f'{amount:.2f}',f'{factor:.8f}',f'{value:.6f}',f'{weight*100:.4f}'] for time,amount,factor,value,weight in zip(times,cash,discount,present,weights)]
add('Q2-1', '折现表：后面所有计算的地基', '面值100，年票息6%，半年付息，3年，YTM5%，列出每期 CF / DF / PV。',
    '先把“年”切成半年格子，再逐格搬钱。最后一期本金不能漏。', '每期r=5%/2=2.5%；DFₖ=1/1.025ᵏ；PVₖ=CFₖ×DFₖ',
    ['共6期；前5期各3，最后一期103。', 'DF从0.975610降到0.862297；越晚收到，折现越多。', '加总PV得到价格，之后所有权重都除以这个价格。'], f'P₀ = {p0:.6f}。',
    'k=6是第6个半年，不是第6年；最后103不能写成100或3。',bars('每笔现金流的现值', [f'{time:g}年' for time in times],present,'美元现值'),
    '最后一根柱子巨大，是本金让到期日的现值权重特别高。', '最后一期的折现指数是3还是6？', '6，因为每期利率2.5%对应半年。',table=cf_table)
add('Q2-2', 'Macaulay久期：现金流现值的重心', '由折现表计算加权平均收款时间，保留4位小数。',
    '把现值当重量，放在时间轴上。久期就是这些重量的平衡点，不是法律到期日。', 'D_Mac = Σ[tₖ × (PVₖ/P₀)]',
    ['用每期PV除以P₀，得到总和为1的权重。', '用年计时间0.5、1、1.5、2、2.5、3逐个乘权重。', '加总；由于提前收到部分票息，重心在3年之前。'],f'D_Mac = {mac:.4f} 年。',
    '不能直接平均6个日期；每笔现金流的现值不同，权重不同。',bars('哪一笔钱把时间重心拉向到期日？',[f'{time:g}年' for time in times],[weight*100 for weight in weights],'现值权重（%）'),
    f'最后一期占{weights[-1]*100:.2f}%，所以重心{mac:.4f}年靠近3年，但不等于3年。', '若把票息全删掉，只留3年后本金，重心在哪里？','正好3年。',table=cf_table)
add('Q2-3', '修正久期：把重心换成价格敏感度', '由 Macaulay 久期计算 Modified Duration。',
    'Macaulay是时间重心；修正久期把它换成“收益率变一点，价格百分比动多少”。', 'D_mod = D_Mac/(1+y/m) = 2.7931927/1.025',
    ['确认收益率是年化5%，付息频率m=2。', '分母使用1+0.05/2，不是1.05。', '修正久期可写为−(1/P)×dP/dy，y是小数形式的年化收益率。'], f'D_mod = {duration:.6f}。',
    '两个久期相近但不相同；套价格近似时用修正久期。',bars('同一债券，两种久期',[ 'Macaulay（年）','Modified（对年化y）'],[mac,duration],'数值'),
    '这张比较图只帮助区分定义，不是两项可相加的风险。', '分母中的m为什么要等于2？','因为每年半年付息两次，报价按半年复利。')
add('Q2-4', '2.725究竟在说什么？', '解释修正久期的经济意义。',
    '把它想成价格的局部杠杆：收益率上升，债券价格往反方向动。变化很小时，这条直线很好用。', 'ΔP/P ≈ −D_mod × Δy',
    ['1个百分点 = 0.01；10bp = 0.001；1bp = 0.0001。', f'收益率升10bp：相对价格约变 −{duration:.6f}×0.001 = −{duration*.1:.6f}%。', f'绝对金额约变 −P₀×D_mod×0.001 = −{p0*duration*.001:.6f}。'],
    '小幅升息→价格跌；小幅降息→价格涨。它是局部近似，不是保证。', '久期2.725不代表利率上升1%时只跌0.02725%，也不是美元金额。',
    line('基准点附近：真实价格与切线很接近',[value/100 for value in range(450,551)], [('真实价格',[bond(value/10000) for value in range(450,551)]),('久期切线',[p0*(1-duration*(value/10000-.05)) for value in range(450,551)])],'YTM（%）','价格'),
    '横轴只放大到4.5%～5.5%，两线接近；不要把局部直线外推太远。','收益率下降10bp，久期预测价格百分比怎么变？',f'约上升{duration*.1:.4f}%。')
approx_duration = (bond(.049)-bond(.051))/(2*p0*.001)
add('Q2-5', '左右各挪一点，量出切线斜率', '分别用4.9%、5.1%重估，估计修正久期。',
    '不直接求导，用左右两个近邻的“价格差/收益率差”，估计中间点斜率。', 'D̂ = (P₋−P₊)/(2P₀Δy)，Δy=0.001',
    [f'P₋=P(4.9%)={bond(.049):.6f}；P₊=P(5.1%)={bond(.051):.6f}。','左右总跨度是2Δy=0.002，不能漏掉2。','除以P₀并取正方向，得到归一化斜率。'], f'近似 {approx_duration:.6f}；精确 {duration:.6f}，非常接近。',
    'P₊里的“+”是收益率增加，不是价格增加。',bars('利率升降10bp后的价格',[ '4.9%：P₋','5.0%：P₀','5.1%：P₊'],[bond(.049),p0,bond(.051)],'美元价格'),
    '升息时价格更低，所以分子P₋−P₊为正；柱状图从0起，微小差距请看标签。','为什么要同时向上和向下挪？','用中心差分在基准点两侧对称测量，抵消部分低阶误差。')

add('Q3-1', '凸性：斜率还在怎样变化', '计算半年付息债券的精确凸性。',
    '久期只看一阶斜率；凸性看斜率自身怎么变。这只债券随利率上升而跌，但跌得越来越缓。',
    'C = [Σ PVₖ(k²+k)]/[P₀m²(1+y/m)²] = (1/P₀)×d²P/dy²',
    ['沿用Q2的PV，k取1～6，m=2。','每项乘k(k+1)，再加总。','除以P₀、4和1.025²；用年化y求导，不能混半年利率口径。'], f'C = {convexity:.6f}（年²口径）。',
    '“凸”不是价格上涨；下降的曲线也能有正二阶导数。',line('拉宽横轴，弯曲才能看清',rate_percent,[('真实价格',price_series),('基准久期切线',tangent)],'YTM（%）','价格'),
    '向右走，蓝线越来越平；蓝线在橙色切线上方。图中0%～35%用于形状演示，不是利率预测。','蓝线下降，但逐渐变平，对应正凸性还是负凸性？','正凸性。斜率由更负变得较不负，二阶导数大于0。')
approx_convexity=(bond(.04)+bond(.06)-2*p0)/(p0*.01**2)
add('Q3-2', '用三点量弯曲，不只量坡度', '用4%、5%、6%三点，计算差分凸性。',
    '如果是一条直线，左右端点平均值应该等于中点；偏离这个关系，正是弯曲的证据。', 'Ĉ = (P₋+P₊−2P₀)/(P₀Δy²)，Δy=0.01',
    [f'P(4%)={bond(.04):.6f}，P(6%)={bond(.06):.6f}。',f'端点平均={(bond(.04)+bond(.06))/2:.6f}，高于中点{p0:.6f}。','把“多出来”的量除以P₀与步长平方，得到曲率估计。'],f'差分凸性 {approx_convexity:.6f}；精确值 {convexity:.6f}。',
    '本题100bp=0.01，不是Q2-5的10bp；分母是步长平方。',
    bars('曲线中点低于两端连线的中点',['P(5%)','[P(4%)+P(6%)]/2'],[p0,(bond(.04)+bond(.06))/2],'美元价格'),
    '两柱只差约0.04665，正是二阶变化，差值虽小但非零。有限差分不是绝对精确公式。','若价格完全是直线，差分凸性的分子是多少？','0，因为两端平均等于中点。',assumption='原题称100bp估计“更稳健”。数学上步长增大会降低相减消去问题，但也增加截断误差；并非步长越大越精确。')
actual_change=bond(.07)/p0-1
duration_change=-duration*.02
corrected=duration_change+.5*convexity*.02**2
add('Q3-3', '升息200bp：直线与弯线各算一次', '收益率从5%升到7%，分别用久期、久期+凸性估计价格变化。',
    '先沿切线往下走，再加一块向上的凸性修正；对于本题，修正使跌幅小一点。', 'ΔP/P ≈ −D_modΔy + ½C(Δy)²',
    [f'Δy=0.02；久期项={duration_change*100:.6f}%。',f'凸性修正=½×{convexity:.6f}×0.02²=+{.5*convexity*.02**2*100:.6f}个百分点。',f'两项相加={corrected*100:.6f}%；再与真实折现价格比较。'],
    f'久期：{duration_change*100:.4f}%；加凸性：{corrected*100:.4f}%；真实：{actual_change*100:.4f}%。',
    '凸性项前面有½；它是相对价格变化修正，不能直接当美元相加。',bars('升息200bp后的相对价格变化',['久期近似','久期+凸性','真实重估'],[duration_change*100,corrected*100,actual_change*100],'价格变化（%）'),
    '三柱都为负；橙色久期柱更长，表示预测跌得过多。加凸性后接近真实，但仍有高阶残差。','加了正凸性项，升息预测的跌幅变大还是变小？','变小，因为修正项为正，抵消一部分负的久期项。')
shifts=[index/10000 for index in range(-300,301,3)]
add('Q3-4', '为什么两边都修正向上？', '结合价格—收益率图解释久期误差和凸性对持有者的影响。',
    '正凸性曲线在切线上方：升息时，比切线跌得少；降息时，比切线涨得多。这说的是相对切线，不是债券永远赚钱。',
    '½C(Δy)² ≥ 0（本题C>0）；线性误差随冲击平方量级增长',
    ['在基准点两线相切。','离开基准点，真实曲线向上偏离直线；方向不取决于Δy正负。','其他条件相同，正凸性有利于价格表现；但凸性可能有定价成本，也不消除信用风险。'],
    '凸性修正补的是“弯曲”，不是另一种现金收入。', '并非所有债券都正凸：含赎回权债券可能出现负凸性，本题是无期权固定现金流债。',
    line('同幅度升降息：真实曲线都在切线上方',[value*100 for value in shifts],[('真实ΔP',[bond(.05+value)-p0 for value in shifts]),('仅久期',[-p0*duration*value for value in shifts]),('久期+凸性',[p0*(-duration*value+.5*convexity*value**2) for value in shifts])],'YTM变化（百分点）','价格变化（美元）'),
    '左边降息：真实涨更多；右边升息：真实跌更少。绿色二阶近似贴近蓝线但不完全重合。','“正凸性有利”是否意味着利率升高时价格也会上涨？','不是。价格仍可能下降，只是相对久期直线跌得较少。')

amount_a,amount_b=1700000,2400000
assets=amount_a+amount_b
liabilities=3000000
equity=assets-liabilities
wa,wb=amount_a/assets,amount_b/assets
normal=NormalDist()
z99=normal.inv_cdf(.99)
def sigma(rho=.4, sa=.015, sb=.02):
    return math.sqrt(wa**2*sa**2+wb**2*sb**2+2*wa*wb*rho*sa*sb)
sig=sigma()
sd10=assets*sig*math.sqrt(10)
var=z99*sd10
cov_a=wa*.015**2+wb*.4*.015*.02
cov_b=wb*.02**2+wa*.4*.015*.02
marginal_a=z99*math.sqrt(10)*cov_a/sig
marginal_b=z99*math.sqrt(10)*cov_b/sig
component_a=amount_a*marginal_a
component_b=amount_b*marginal_b
stress_sig=sigma(.9,.04)
stress_sd=assets*stress_sig*math.sqrt(10)
stress_var=z99*stress_sd
insolvency=normal.cdf(-equity/stress_sd)
add('Q4-1','资产负债表：先找缓冲垫','计算股票资产总额与所有者权益。',
    '股东承担的是资产减固定负债后的剩余部分。资产跌1美元，负债不动，权益也跌1美元。','A=20,000×85+40,000×60；E=A−L',
    ['股票A市值170万美元，股票B市值240万美元。','总资产410万美元，固定负债300万美元。','权益110万美元，它是吸收资产损失的缓冲垫。'], '资产 $4,100,000；权益 $1,100,000。',
    '计算组合权重用资产410万，不是权益110万。',bars('同一张资产负债表',['资产','固定负债','权益'],[assets,liabilities,equity],'美元'),
    '资产并不等于全是股东的钱。固定负债使权益基数较小，因此同样美元损失对权益更重。','资产损失10万美元且负债不变，权益损失多少？','也是10万美元；不是按权益/资产比例缩小。')
rho_x=[index/100 for index in range(-100,101)]
add('Q4-2','分散化：不是波动率简单平均','相关性0.4，日波动率A为1.5%、B为2%，计算组合日波动。',
    'A和B并不总是一起涨跌。方差的交叉项会告诉你：二者能互相分散多少。','σp² = wA²σA² + wB²σB² + 2wAwBρσAσB',
    [f'市值权重wA={wa:.6f}、wB={wb:.6f}。','日收益率都用小数；相关性不是0.4%。',f'先算方差，再开平方，σp={sig:.8f}。'],f'日波动率 {sig*100:.6f}%。',
    '方差相加不等于标准差相加；不能忘交叉项或平方根。',line('只改变相关性，组合波动怎么变？',rho_x,[('组合日波动（%）',[sigma(value)*100 for value in rho_x])],'相关系数ρ','日波动率（%）'),
    'ρ越大，同涨同跌越强，分散化越弱；本题取0.4，不是图右端1。','相关性升高、其他不变，组合风险通常如何变化？','对本题两个多头头寸，组合方差上升。')
loss_x=[-4*sd10+index*8*sd10/200 for index in range(201)]
add('Q4-3','99%十日VaR：给损失找一个分位点','求权益的99%置信、10日VaR。',
    'VaR是一条尾部分位线，不是最坏损失。负债不波动，所以资产和权益承受同样的美元损失。','VaR = z₀.₉₉ × A × σp × √10；z₀.₉₉=2.3263479',
    [f'10日美元标准差 = {sd10:,.4f}。','正态独立同分布的日损益近似下，时间按√10放大。',f'乘单尾99%分位数2.3263479，得{var:,.4f}美元。'],f'资产VaR = 权益VaR = ${var:,.2f}。',
    '不能用权益110万乘资产收益率波动；也不能用双尾99%的2.576。',line('10日损失分布：右尾仍可能超过VaR',[value/10000 for value in loss_x],[('损失概率密度',[math.exp(-.5*(value/sd10)**2)/math.sqrt(2*math.pi) for value in loss_x])],'损失（万美元；右侧为亏损）','相对密度'),
    f'VaR在右侧{var/10000:.2f}万元处。右尾约1%的模型概率仍可超过它；曲线不是历史实测。','99%VaR是否表示最多只会损失这个数？','不是；模型仍允许约1%的损失超过VaR。',assumption='√10要求日损益独立同分布、波动稳定等时间聚合假设；题目只明确联合正态，此处另作常用近似。')
add('Q4-4','风险有多重，要除以权益缓冲','VaR是否超过当前权益的20%警戒线？','同样46万损失，对410万资产和110万权益的冲击很不一样。银行看的缓冲是权益。','VaR/E = 461,382.88/1,100,000；警戒额=20%×E',
    [f'20%权益 = ${equity*.2:,.0f}。',f'计算VaR/权益={var/equity*100:.4f}%。','比较41.94%与20%，而不是比较VaR与资产的20%。'], '触发警戒：VaR约占权益41.94%。','警戒线触发不等于已经破产，也不是破产概率41.94%。',
    bars('权益能承受多大的风险量？',['20%权益警戒额','99%十日VaR','全部权益'],[equity*.2,var,equity],'美元'),
    'VaR越过警戒柱，但仍低于全部权益；警戒、尾部分位线和破产是三回事。','41.94%是破产概率吗？','不是，是VaR金额除以权益金额的比率。')
add('Q4-5','边际VaR：再多投1美元，风险增多少？','计算A、B的99%十日Marginal VaR。','持仓大不等于每一美元更危险。边际风险问的是一个很小的额外头寸造成的增量。',
    'MVaRᵢ = ∂VaR/∂xᵢ = z√10 × Cov(rᵢ,rp)/σp',
    [f'用比例权重算协方差：CovA={cov_a:.9f}，CovB={cov_b:.9f}。','保持另一股票的美元头寸不变，对本股票美元持仓xᵢ求偏导。',f'结果A={marginal_a:.8f}；B={marginal_b:.8f}美元VaR/美元新增敞口。'],
    f'A：{marginal_a:.6f}；B：{marginal_b:.6f}（美元/美元）。','原题把比例权重与美元权重混用；不说明口径会得到相差资产总额的结果。',
    bars('每新增1美元持仓的边际风险',['股票A','股票B'],[marginal_a,marginal_b],'美元VaR / 美元持仓'),
    'B的柱子更高：不是因为它持仓一定更大，而是其自身波动及与组合的协动共同作用。','要减掉相同美元持仓，优先看边际VaR还是单个持仓规模？','优先比较边际VaR，衡量每美元减仓的局部风险改善。',
    assumption=f'采用美元持仓xᵢ口径。若固定总额V并对独立比例权重wᵢ形式求偏导，导数为V×MVaR，即A={assets*marginal_a:,.2f}、B={assets*marginal_b:,.2f}美元；这不是有wA+wB=1约束下的再平衡方向导数。原题CVaR应相应配比例权重，不能再乘美元头寸。')
add('Q4-6','成分VaR：总风险分账单','求两只股票Component VaR，并核对总和。','把“每美元的边际风险”乘“持有多少美元”，得到这一资产在组合里的风险账单。','CVaRᵢ = xᵢ × MVaRᵢ；ΣCVaRᵢ = VaR',
    [f'A：1,700,000×{marginal_a:.8f}={component_a:,.4f}。',f'B：2,400,000×{marginal_b:.8f}={component_b:,.4f}。','两项相加回到总VaR，这是齐次风险函数的Euler分解。'],
    f'A ${component_a:,.2f}；B ${component_b:,.2f}；合计 ${var:,.2f}。','Component VaR不是每只股票独立持有时的Standalone VaR。',bars('分账后的组合VaR',['A的成分','B的成分','总VaR'],[component_a,component_b,var],'美元'),
    '前两柱相加等于第三柱。Component VaR在这里不是Conditional VaR/ES。','两只股票独立持有时的VaR可否直接相加等于组合VaR？','一般不行，那会漏掉相关性带来的分散化。')
add('Q4-7','卖哪只？看同样15万元的边际收益','CEO要卖掉15万美元股票，优先卖哪只？','公平比较要用相同卖出金额。把边际VaR当作每美元减仓能节约的风险。','局部VaR减少 ≈ MVaRᵢ × 150,000',
    [f'卖A预计减少VaR ${150000*marginal_a:,.2f}。',f'卖B预计减少VaR ${150000*marginal_b:,.2f}。','B改善更多；卖15万不是无限小变化，精确执行时需要重算组合。'], '按边际结果优先卖股票B。','结论是题设风险目标下的局部分析，不包含交易成本、收益预期或流动性。',bars('同卖15万美元，局部风险减少量',['卖股票A','卖股票B'],[150000*marginal_a,150000*marginal_b],'预计美元VaR减少'),
    '这里比较的是风险下降的绝对金额，不是卖出的股数。','减仓以后，还能永远沿用原来的边际VaR吗？','不能，持仓结构改变后组合波动及边际贡献会变。')
add('Q4-8','压力来了：波动与相关性一起变坏','ρ升到0.9、A日波动升到4%，重新求99%十日VaR。','危机不只让一只股票更抖，也让两只股票一起抖。分散化在最需要时可能变弱。','σstress² = wA²×0.04² + wB²×0.02² + 2wAwB×0.9×0.04×0.02',
    ['持仓金额和初始资产价值保持不变；B波动仍为2%。',f'压力组合日波动={stress_sig*100:.6f}%。','仍按题目的正态与√10近似计算VaR。'],f'压力VaR = ${stress_var:,.2f}，占权益{stress_var/equity*100:.2f}%。',
    '不能只改相关性而忘改A波动；也不能把日波动4%直接当10日波动。',bars('同样持仓，不同市场环境',['原情景VaR','压力情景VaR','权益缓冲'],[var,stress_var,equity],'美元'),
    '资产和负债账面数量没变，模型给出的尾部风险却显著增加。','压力情景中，B的日波动率改成4%了吗？','没有，题目只把A改为4%；B仍是2%。')
equity_x=[-4+index*8/200 for index in range(201)]
add('Q4-9','破产：损失吃掉整块权益','压力情景下，求10日后权益小于0的概率。','先找破产门槛：资产得从410万跌到300万以下，也就是至少亏掉110万。',
    'Pr(E₁₀<0) = Φ[−E₀/(A₀σstress√10)]',
    [f'压力10日美元标准差={stress_sd:,.4f}。',f'破产阈值z=−1,100,000/{stress_sd:,.4f}={-equity/stress_sd:.6f}。',f'查标准正态左尾得到{insolvency:.8f}。'],f'10日末技术性资不抵债概率 ≈ {insolvency*100:.6f}%。',
    'VaR/权益不是破产概率；10日末破产概率也不是期间任意一天曾触线的概率。',line('压力情景：标准化权益变动',[value for value in equity_x],[('标准正态密度',[math.exp(-value**2/2)/math.sqrt(2*math.pi) for value in equity_x])],'权益变动 / 十日标准差','概率密度'),
    f'破产对应横轴低于{-equity/stress_sd:.3f}的左尾。密度的高度不是概率，要看尾部面积。','如果问10天内“任何时点曾经破产”，这个结果能直接用吗？','不能。那是路径首次穿越问题，需额外动态模型或模拟。',assumption='采用零均值、固定初始敞口、正态美元损益近似；未模拟再平衡、价格路径与流动性冲击。')
add('Q4-10','为什么历史VaR看不到全部生存风险？','解释仅披露历史数据VaR的局限。','后视镜反映过去的道路，却不保证下一段路没有急弯。历史参数并不是危机参数。','历史参数 → 风险估计；参数/分布改变 → 估计可能失效',
    ['历史低波动、低相关性可能掩盖危机时共振。','正态与稳定波动假设可能忽略厚尾、跳跃、市场冻结和强平折价。','VaR不告诉你越过阈值后还能亏多惨；结合压力测试、ES、流动性及资本缓冲分析。'], '风险披露必须同时交代模型假设、压力损失与资本承受力。','不能说“历史法一定低估”或“ES能消除模型风险”；不同样本和方法也可能高估。',
    flow('从参数到生存风险，中间有模型假设',['历史样本\n波动与相关性','模型假设\n正态、独立、稳定','尾部估计\nVaR不是上限','生存缓冲\n权益与流动性']),
    '箭头不是事实保证；每一步都可能因市场状态改变而失效。','VaR没有描述阈值以外损失大小，应补充什么指标？','可以补充ES（预期短缺）及压力测试；仍须检查各自假设。')

ead,pd,lgd,tax,shock=60000000,.011,.5,.22,.024
gross=(.074-.055+.006-.002)*ead
el=pd*lgd*ead
net=(gross-el)*(1-tax)
capital=ead*4*shock
raroc=net/capital
target=.15*capital
max_lgd=(gross-target/(1-tax))/(pd*ead)
max_duration=net/(.15*ead*shock)
extra=(target-net)/(1-tax)
add('Q5-1','银行审批：收益先扣损失，再看资本','求首年税后净收益和RAROC，能否达到15%？','贷款不是“利息收入/贷款本金”就算结束。预期损失从利润扣；风险资本作为分母承担意外风险。',
    'EL=PD×LGD×EAD；NI=[(7.4%−5.5%+0.6%−0.2%)EAD−EL]×78%；CaR=EAD×D×ΔR',
    [f'净利息+首年费用−OPEX = ${gross:,.0f}；EL=${el:,.0f}。',f'税后净收入=({gross:,.0f}−{el:,.0f})×78%=${net:,.0f}。',f'CaR=60,000,000×4×2.4%=${capital:,.0f}；RAROC=NI/CaR。'],
    f'税后NI=${net:,.0f}；RAROC={raroc*100:.5f}% < 15%，不达标。','0.6%手续费只在首年全额确认；不能把6年期限代替4年久期。',
    bars('一笔贷款，两类扣除与一条门槛',['扣EL前收益','预期损失EL','税后NI','15%所需税后NI'],[gross,el,net,target],'美元'),
    'NI是每年的收益流，CaR是风险资本存量；不要把贷款本金6,000万当RAROC分母。','贷款期限6年，计算本题CaR为什么用4年？','公式要求久期，题目明确给出的摊还后久期是4年。',assumption='严格采用原题简化CaR公式，不把它解释为完整监管资本模型。首年收入不代表以后每年同样RAROC。')
lgd_axis=[index for index in range(0,81)]
add('Q5-2','担保降LGD：利润缺口有多大？','其他不变，LGD最大降到多少才能刚好达标？','担保在本题只改善回收，降低EL，从而抬高利润；题设没有让它降低风险资本。','[(1,380,000−0.011×LGD×60,000,000)×0.78]/5,760,000=15%',
    [f'目标NI=15%×CaR=${target:,.0f}。',f'税前扣EL后收益至少为{target:,.0f}/0.78。','反解EL上限，再除以PD×EAD，得到LGD上限。'],
    f'LGD ≤ {max_lgd*100:.6f}%（由50%降至少{(lgd-max_lgd)*100:.4f}个百分点）。','是LGD降“到”41.26%，不是在50%上再减41.26个百分点。',
    line('担保改善回收，RAROC向上走',lgd_axis,[('RAROC（%）',[(gross-pd*(value/100)*ead)*(1-tax)/capital*100 for value in lgd_axis]),('审批线15%',[15]*len(lgd_axis))],'LGD（%）','税后RAROC（%）'),
    '横轴向右表示损失率更高，所以RAROC向下；交点左侧才达标。','本题担保改变的是PD还是LGD？','LGD；PD仍为1.10%。')
duration_axis=[index/10 for index in range(10,61)]
add('Q5-3','缩短久期：把分母压下来','LGD仍50%，最大允许久期是多少？','利润不变，风险资本随久期缩短而下降，RAROC就会上升。缩短久期不等于直接改合同期限。','Dmax = NI/(15%×EAD×ΔR)',
    [f'首年税后收益保持${net:,.0f}。','令RAROC=15%，将未知D放在分母反解。',f'Dmax={net:,.0f}/(0.15×60,000,000×0.024)。'],
    f'最大久期 {max_duration:.6f} 年，需从4年降到此值或更低。','季度还本不自动等于0.25年久期；需要按新现金流重算实际久期。',
    line('缩短久期降低资本占用',duration_axis,[('RAROC（%）',[net/(ead*value*shock)*100 for value in duration_axis]),('审批线15%',[15]*len(duration_axis))],'久期（年）','税后RAROC（%）'),
    '图上低于3.7917年的左侧达标。该图把收益固定，仅隔离久期对分母的影响。','把还本频率从每年改成每季，能直接断言久期缩到四分之一吗？','不能，需要新摊还安排和贴现现金流才能确定。')
add('Q5-4','认股权证：补的是税前还是税后？','权证不增加资本占用，首年收入同税率，最少需要多少税前额外收入？','先算税后利润差多少，再反推税前收入。税会吃掉新增收益的一部分。','额外税前收入 = (目标税后NI−现有税后NI)/(1−税率)',
    [f'税后缺口=${target-net:,.0f}。','新增收入仅留下78%，所以不能直接拿缺口当税前收入。',f'税前缺口={target-net:,.0f}/0.78。'],f'至少 ${extra:,.2f} 税前额外收入。','本题假定权证不增加风险资本且全额首年确认；真实业务不一定满足。',
    bars('同一笔补贴利润：税前与税后',['税后缺口','所需税前收入','其中新增税额'],[target-net,extra,extra*tax],'美元'),
    '税前收入减新增税额，才等于45,000的税后缺口。','若额外收入只有45,000税前，够吗？','不够；税后只有35,100，低于45,000缺口。')

treasury=[.022,.028,.034]
curves={'A':[.03,.038,.045],'BBB':[.039,.051,.06],'BB':[.058,.071,.079],'B':[.083,.098,.112]}
rf1,rf2=1/1.022,1/1.028**2
bbb1,bbb2=1/1.039,1/1.051**2
recovery=.4
cp1=(1-bbb1/rf1)/(1-recovery)
cp2=(rf2+recovery*cp1*(rf1-rf2)-bbb2)/((1-recovery)*rf2)
cp2_maturity=(1-bbb2/rf2)/(1-recovery)
conditional=(cp2-cp1)/(1-cp1)
states={}
for rating,(s1,s2,s3) in curves.items():
    f12=(1+s2)**2/(1+s1)-1
    f13=math.sqrt((1+s3)**3/(1+s1))-1
    states[rating]=dict(f12=f12,f13=f13,value=6.5/(1+f12)+106.5/(1+f13)**2)
add('Q6-1','从利差里读违约：先交代回收时点','由无风险与BBB零息曲线，提取1年与2年累计风险中性PD。',
    '同样未来1元，有违约风险的债权现值更低。用有风险价格与无风险贴现的差距，反推模型里的违约概率。',
    'B₁=D₁[1−(1−R)cp₁]；B₂=D₂(1−cp₂)+R[D₁cp₁+D₂(cp₂−cp₁)]',
    [f'D₁={rf1:.8f}、D₂={rf2:.8f}；B₁={bbb1:.8f}、B₂={bbb2:.8f}。',f'cp₁=(1−B₁/D₁)/0.6={cp1*100:.6f}%。','主口径：违约当年末立即回收面值40%；第1年违约回收用D₁，第2年违约回收用D₂，解线性方程。'],
    f'当年末回收：cp(1)={cp1*100:.6f}%；cp(2)={cp2*100:.6f}%。',
    '题目只说年末违约，未完全交代回收支付时点；不同口径不能混在同一套后续计算里。',
    bars('累计PD：回收时点会改变反推结果',['第1年','第2年：当年末回收','第2年：到期才回收'],[cp1*100,cp2*100,cp2_maturity*100],'风险中性累计PD（%）'),
    '两种2年结果都清楚标注假设，不将某一个冒充唯一官方答案。信用利差也可能包含流动性等风险溢价。','这里反推的是现实频率PD，还是用于定价的风险中性PD？','风险中性Q测度PD；不是直接观测的现实P测度违约频率。',
    assumption=f'主口径为违约年末立即回收面值。若所有违约回收延迟到第2年，cp(2)={cp2_maturity*100:.6f}%；这是另一自洽假设，不是算术错误。')
add('Q6-2','先活过一年，再谈第二年违约','求第二年条件违约概率p(1,2)。','累计违约是从起点往后看；条件违约是先筛掉已在第一年违约者，只对幸存者问问题。','p(1,2) = [cp(2)−cp(1)]/[1−cp(1)]',
    [f'第2年新增无条件违约概率={((cp2-cp1)*100):.6f}%。',f'第1年末仍存活概率={(1-cp1)*100:.6f}%。','用新增违约除以存活概率；得到存活条件下的第二年PD。'],
    f'p(1,2)={conditional*100:.6f}%（当年末回收口径）。','只做cp(2)−cp(1)得到的是新增无条件概率，不是条件概率。',
    bars('分清累计、增量、条件概率',['累计cp1','累计cp2','第2年新增','第2年条件PD'],[cp1*100,cp2*100,(cp2-cp1)*100,conditional*100],'概率（%）'),
    '最后一柱除以幸存者基数，所以高于第三柱。', '分母为什么不是1，而是1−cp(1)？','因为问题已经给定债券存活至第1年末。',assumption=f'若沿用到期回收口径，第二年条件PD为{(cp2_maturity-cp1)/(1-cp1)*100:.6f}%；需整套一致使用。')
stay=1-.058-.071-.017-.0273
add('Q6-3','迁移矩阵：一行必须加到100%', '把第1年PD填入BBB→D，反推BBB→BBB。','这是一行互斥且穷尽的年末状态。先填违约，再用总和100%补余数。','BBB→BBB = 100%−5.80%−7.10%−1.70%−2.73%',
    [f'p(0,1)=cp(1)={cp1*100:.6f}%，按题意四舍五入至2.73%。','已知A=5.80%、BB=7.10%、B=1.70%。','剩余82.67%留在BBB；总和正好100%。'], 'BBB→Default = 2.73%；BBB→BBB = 82.67%。','这是题目要求的机械填表，不代表混合P/Q后矩阵就有理论一致性；Q6-6会指出问题。',
    bars('BBB出发，一年后五种去向',['A','BBB','BB','B','Default'],[5.8,82.67,7.1,1.7,2.73],'概率（%）'),
    '最大柱是维持BBB；非零尾部违约状态虽小，也可能对损失分布很重要。','填写后行和为100%，就能证明测度一致吗？','不能。归一化只是数学合法性，不能消除经济测度不一致。')
forward_table=[['评级','S₁','S₂','S₃','f₁,₂','f₁,₃']] + [[rating]+[f'{value*100:.4f}%' for value in curves[rating]]+[f'{state["f12"]*100:.6f}%',f'{state["f13"]*100:.6f}%'] for rating,state in states.items()]
add('Q6-4','远期利率：拆掉第一年那一段','由现时零息曲线算T=1后1年、2年的年化远期利率。','两条投资路径要对上：从今天锁到t年，或先投1年，再续投剩余区间。用复利累计因子相除。',
    'f₁,₂=(1+S₂)²/(1+S₁)−1；f₁,₃=[(1+S₃)³/(1+S₁)]^(1/2)−1',
    ['每个评级分别取自己的S₁、S₂、S₃，不混用国债曲线。','先除去第一年的累计因子1+S₁。','1→3跨两年，必须开平方后减1，才能得到年化利率。'], '四个评级的8个远期利率见下表。','f₁,₃是跨2年的年化远期利率，不是两年累计收益；也不是S₃−S₁。',
    line('信用越弱，题设曲线对应的远期越高',[1,2],[ (rating,[state['f12']*100,state['f13']*100]) for rating,state in states.items() ],'T=1之后的期限（年）','年化远期利率（%）'),
    '每条线连接该评级的1年和2年远期；不是预测未来实际利率一定沿线走。','为什么算f₁,₃需要开平方？','因为剩余区间有两年，要把两年累计因子换成年化率。',table=forward_table,
    assumption='遵循原题，用由当前评级曲线导出的远期曲线作为一年后的情景重估贴现曲线；这不是一般意义上对未来实际评级利率的无条件预测。')
state_table=[['年末评级','年末价值（不含第1年票息）']] + [[rating,f'${state["value"]:.6f}'] for rating,state in states.items()]+[['Default','$40.000000']]
add('Q6-5','一年后重估：已经拿到的钱不要再算','第1年票息刚付，求A/BBB/BB/B四种状态的除息价值；违约按40%回收。','站在一年后，未来只剩第2年的6.5与第3年的106.5；刚收到的6.5已经在过去。',
    'V₁(r)=6.5/(1+f₁,₂,r)+106.5/(1+f₁,₃,r)²；V₁(D)=40',
    ['对于非违约状态，列出一年后、两年后的两笔剩余现金流。','分别用对应评级的1年/2年远期利率折现。','违约状态不再照常付剩余票息，而按面值100×40%回收。'],
    'A $102.3391；BBB $99.0208；BB $95.6910；B $89.7200；D $40。','第1年6.50不得重复加入除息价格；若问含票息财富，要另说明股息/回收约定。',
    bars('评级迁移造成的期末价值分叉',['A','BBB','BB','B','Default'],[state['value'] for state in states.values()]+[40],'美元价值'),
    '信用更弱的评级以更高收益率贴现，价值更低；违约状态是回收，不是一条更高收益率曲线。','106.5为什么要除以远期利率因子的平方？','因为从T=1看，最后一期还有两年。',table=state_table)
add('Q6-6','P与Q：不是同一种“概率”','批判把市场隐含PD塞进历史迁移矩阵的理论缺陷。','P回答现实里发生多少次；Q把风险溢价吸收到概率权重中，用于定价。同叫概率，但不是同一把尺。',
    'P：现实频率与风险预测；Q：无套利定价权重；两者之间需要一致的测度转换',
    ['历史评级迁移矩阵通常估计现实测度P下的频率。','由债券曲线反推出的PD属于风险中性Q口径且依赖回收与利差假设。','只替换D列、把差额塞入BBB，不会自动构造完整一致的P或Q矩阵；还可能扭曲非违约迁移结构。'],
    '行和100%只保证形式合法，不保证概率测度、定价和风险评估一致。','Q不是“更准确的真实概率”，P也不是“落后的概率”；用途不同。',
    flow('两种任务，要用两套一致的口径',['现实世界 P\n历史频率、风险预测','风险溢价 / 测度转换\n不能只改一列','定价世界 Q\n市场价格、无套利']),
    '中间的转换需要模型；箭头不是对所有评级状态都已完成的校准。','仅把整行重新归一化，能修复P/Q混合吗？','不能；需要理论一致的完整迁移/定价模型与风险溢价校准。')
add('Q6-7','隐含PD通常更高，但不是定理','用收益率隐含PD替代历史PD，EL或VaR一般偏高还是偏低？','投资者通常要求违约风险补偿，所以信用利差不只反映平均实际损失。把整段利差都解释成PD，可能把风险溢价也当违约。',
    '同EAD、LGD下：EL=PD×LGD×EAD；VaR还取决于完整尾部分布',
    ['通常正的信用风险溢价使市场隐含Q-PD高于历史P-PD。','固定LGD与EAD时，较高PD使EL机械上升。','VaR依赖迁移、相关性、离散分位点和损失定义，不能从“PD更高”推出所有模型下VaR必然更高。'],
    '通常可能高估现实违约频率与EL；VaR常有上偏倾向，但非普遍保证。','历史PD也存在样本偏差；信用利差还含流动性溢价。不能把Q>P当作永恒定理。',
    flow('把利差全部翻译成违约，可能混入什么？',['市场信用利差','预期违约补偿\n＋信用风险溢价\n＋流动性等成分','全算成PD？\n可能高估现实EL']),
    '此图是概念分解，不是从题中估计出的定量利差占比。','若只知道PD更高，能断言任意信用组合的VaR都更高吗？','不能。尤其离散分布中，分位点跳跃、损失基准及其他迁移状态都会影响VaR。')


def main():
    attach_knowledge(QUESTIONS)
    attach_plain_language(QUESTIONS)
    attach_visuals(QUESTIONS)
    attach_walkthroughs(QUESTIONS, globals())
    attach_details(QUESTIONS, globals())
    attach_learning_context(QUESTIONS)
    attach_math_notation(QUESTIONS)
    reader = PdfReader(ROOT/'assets/reference.pdf')
    pages = [page.extract_text() for page in reader.pages]
    full = '\n'.join(pages)
    original = {}
    for match in re.finditer(r'Q([1-6])-([0-9]+)\s*:', full):
        following = full[match.end():]
        end = re.search(r'(?:•\s*Q[1-6]-[0-9]+\s*:|\nQuestion [1-6]\b|\nPart (?:I|II|III)\b)', following)
        original[f'Q{match[1]}-{match[2]}'] = following[:end.start() if end else 1600].strip()[:2300]
    for question in QUESTIONS:
        question['pages'] = [number for number,text in enumerate(pages,1) if re.search(re.escape(question['id'])+r'(?!\d)\s*:?',text)]
        question['original'] = original.get(question['id'], 'Compared to using historical default probabilities, would credit risk calculated using yield curve-implied default probabilities generally be overestimated or underestimated? Why?')
        if question['id'] in ['Q3-1', 'Q3-4']:
            question['chart']['shadeBetween'] = True
            question['chart']['markers'] = [{'x': 5 if question['id']=='Q3-1' else 0, 'label': '基准点：YTM 5%'}]
        if question['id']=='Q3-4':
            question['companion'] = line('把两条线的差距单独画出来：两边都向上', [value*100 for value in shifts],
                [('真实价格−久期直线', [bond(.05+value)-p0+p0*duration*value for value in shifts]),
                 ('二阶凸性修正', [p0*.5*convexity*value**2 for value in shifts])],
                'YTM变化（百分点）', '美元差额（不是债券价格）')
        if question['id'] == 'Q4-3':
            question['chart']['markers'] = [{'x':var/10000,'label':f'99% VaR：{var/10000:.2f}万元'}]
        if question['id'] == 'Q4-9':
            question['chart']['markers'] = [{'x':-equity/stress_sd,'label':f'资不抵债阈值 z={-equity/stress_sd:.3f}'}]
        if question['id'] == 'Q1-6':
            question['chart']['markers'] = [{'x':ytm*100,'label':f'交点YTM：{ytm*100:.4f}%'}]
    expected = [f'Q{group}-{number}' for group,count in enumerate([6,5,4,10,4,7],1) for number in range(1,count+1)]
    assert [question['id'] for question in QUESTIONS] == expected
    result = dict(groups=GROUPS,questions=QUESTIONS,sourceHash=hashlib.sha256((ROOT/'assets/reference.pdf').read_bytes()).hexdigest(),
                  metrics=dict(price=p0,mac=mac,duration=duration,convexity=convexity,var=var,stress_var=stress_var,net=net,raroc=raroc,cp1=cp1,cp2=cp2),
                  simulator=dict(curves=curves))
    (ROOT/'data.js').write_text('window.COURSE = '+json.dumps(result,ensure_ascii=False,allow_nan=False)+';\n',encoding='utf-8')
    (ROOT/'audit.json').write_text(json.dumps(dict(question_count=len(QUESTIONS),pages=len(pages),question_ids=expected,pdf_sha256=result['sourceHash'],metrics=result['metrics']),ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Generated {len(QUESTIONS)} question explanations with source pages, charts and checks.')


if __name__ == '__main__':
    main()
