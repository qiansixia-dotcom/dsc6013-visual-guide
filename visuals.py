import math


def attach_visuals(questions):
    items = {question['id']: question for question in questions}

    def replace(identifier, chart, read):
        items[identifier]['chart'] = chart
        items[identifier]['read'] = read

    schedules = {
        'Q1-1': ([1, 2, 3], [100, 100, 1100], lambda time: 1.08 ** -time),
        'Q1-2': ([3], [1000], lambda time: 1.08 ** -time),
        'Q1-3': ([period / 4 for period in range(1, 13)], [25] * 11 + [1025], lambda time: 1.02 ** (-4 * time)),
        'Q1-4': ([1, 2, 3], [100, 100, 1100], lambda time: math.exp(-.08 * time)),
        'Q1-5': ([1, 2, 3], [60, 80, 1120], lambda time: 1.08 ** -time),
        'Q2-1': ([period / 2 for period in range(1, 7)], [3] * 5 + [103], lambda time: 1.025 ** (-2 * time)),
    }
    for identifier, (times, cash, discount) in schedules.items():
        present = [amount * discount(time) for time, amount in zip(times, cash)]
        replace(identifier, dict(type='timeline', title='沿时间轴逐笔折现，再把现值相加', times=times, cash=cash, present=present),
                '横向位置代表收到现金流的时间；上方是未来金额，下方是折现后的现值。箭头等长仅示意收款，不编码金额；现值之和才是今天价格。季度图可横向滑动，悬停查看精确值。')
    times, cash, discount = schedules['Q2-1']
    present = [amount * discount(time) for time, amount in zip(times, cash)]
    weights = [value / sum(present) for value in present]
    replace('Q2-2', dict(type='centroid', title='久期就是现值权重的时间重心', times=times, weights=weights, center=sum(time * weight for time, weight in zip(times, weights))),
            '圆面积与现金流现值权重成正比，不是半径。末期本金权重大，把重心拉向3年；提前收息又把重心拉回到2.7932年。三角支点表示加权平均时点，不是新的现金流。')
    replace('Q2-3', dict(type='flow', title='同一组现金流：从收款重心换成价格敏感度', nodes=['Macaulay\n2.793193 年', '除以 1+y/2\n÷ 1.025', 'Modified\n2.725066 年']),
            '从左到右看转换：Macaulay回答平均何时收回现值；Modified回答收益率变化时价格相对变化多少。两者含义不同，不宜用并列柱比较大小代替解释。')
    def price(rate):
        return sum(amount / (1+rate/2)**(2*time) for time, amount in zip(times, cash))

    base = price(.05)
    replace('Q2-5', dict(type='line', title='把10bp附近放大：两侧价格量中心斜率', x=[4.9, 5, 5.1], series=[dict(name='真实价格（三点）', values=[price(.049), base, price(.051)])], xlabel='YTM（%）；局部放大，纵轴不从0开始', ylabel='债券价格（美元）', markers=[dict(x=5, label='基准收益率5%')]),
            '横轴是真正的4.9%、5%、5.1%位置，不是三种类别。用左右价格差除以收益率跨度0.002得到斜率，再除以基准价并取负得到修正久期。纵轴已局部放大。')
    middle = (price(.04)+price(.06))/2
    axis = [4+index/100 for index in range(201)]
    replace('Q3-2', dict(type='line', title='端点连线减真实曲线：中间鼓起的就是二阶差额', x=axis, series=[dict(name='弦线价格−真实价格', values=[price(.04)+(value-4)/2*(price(.06)-price(.04))-price(value/100) for value in axis])], xlabel='YTM（%）', ylabel='差额（美元），不是债券价格', markers=[dict(x=5, label=f'5%时差额 ${middle-base:.6f}')]),
            '先用4%和6%端点连成弦线，再减去真实曲线。两个端点差额为0，中间为正；5%处差额乘2才是差分凸性分子。这是差额图，不能当成价格曲线本身。')
    items['Q3-2']['chart']['floorZero'] = True
    replace('Q4-1', dict(type='stack', title='资产由负债与权益共同融资：两边必须相等', rows=[dict(label='资产 $410万', values=[170, 240], labels=['A 170', 'B 240']), dict(label='融资 $410万', values=[300, 110], labels=['负债 300', '权益 110'])], unit='万美元'),
            '两条等长带表示同一总额410万美元。上方分资产，下方分融资；权益是资产减负债后的110万缓冲，而不是额外一块资产。')
    replace('Q4-4', dict(type='gauge', title='损失占权益：警戒线不等于破产线', value=461382.879503 / 1100000 * 100, threshold=20),
            '统一以权益为100%：20%是题设警戒线，VaR约占41.94%，100%才是吃掉全部当前权益。这里是金额比例，不是破产概率。')
    replace('Q4-6', dict(type='stack', title='持仓占比不等于风险贡献占比', rows=[dict(label='持仓占比', values=[170/410*100, 240/410*100], labels=['A 41.46%', 'B 58.54%']), dict(label='VaR贡献', values=[133701.273742/461382.879503*100, 327681.605761/461382.879503*100], labels=['A 28.98%', 'B 71.02%'])], unit='每行加总100%'),
            '两行都归一到100%，所以只能比较份额，不能把持仓美元和VaR美元直接相加。B的风险份额大于持仓份额；下方两块美元贡献合计等于总VaR。')
    replace('Q5-1', dict(type='waterfall', title='收益如何一步步变成税后净收入', labels=['扣EL前收益', '减预期损失', '减所得税', '税后净收入'], changes=[1380000, -330000, -231000], target=864000),
            '每一步从上一余额出发：138万减33万预期损失，再减23.1万税，留下81.9万。虚线86.4万是15% RAROC要求的税后收益，不是风险资本本身。')
    replace('Q5-4', dict(type='waterfall', title='税前新增收益，要先过税这一关', labels=['新增税前收入', '减22%税', '新增税后收入'], changes=[57692.3076923, -12692.3076923], target=45000),
            '税前57,692.31美元扣税后，才补齐45,000美元的税后缺口。不能把税后差额直接当成所需税前收入。')
    cp1, cp2 = .0272698107154, .0727669797537
    for identifier in ['Q6-1', 'Q6-2']:
        replace(identifier, dict(type='tree', title='先存活，再分支：条件概率的分母在哪里', root='今天：存活 100%', branches=[
            dict(label=f'第1年违约 {cp1*100:.4f}%', children=['进入违约状态', '当年末回收面值40%']),
            dict(label=f'第1年存活 {(1-cp1)*100:.4f}%', children=[f'次年条件PD {(cp2-cp1)/(1-cp1)*100:.4f}%', f'起点看新增违约 {(cp2-cp1)*100:.4f}%'])]),
                '分支文字是概率，不用线宽表示概率。第二年的条件PD只针对首年幸存者；乘回首年存活概率才是从今天看第二年新增违约的概率。累计PD等于两个年度新增概率相加；此图采用违约当年末回收口径。')
    replace('Q6-3', dict(type='heatmap', title='完整迁移矩阵：每行各有自己的起点', columns=['A', 'BBB', 'BB', 'B', 'D'], rows=['A', 'BBB', 'BB', 'B'], values=[[91.8, 6.4, 1.2, .35, .25], [5.8, 82.67, 7.1, 1.7, 2.73], [.6, 7.5, 79.8, 10.3, 1.8], [.25, .75, 7.8, 80.7, 10.5]], unit='概率 %；颜色线性对应0–100%', highlight=1),
            '纵向是起始评级，横向是一年后状态；框出的BBB行是本题填空。每行合计100%，深色表示概率较大；归一化不能消除用Q违约率替换P历史概率的测度混合问题。')
    replace('Q6-5', dict(type='tree', title='一年后除息重估：不同评级对应不同价格', root='T=1：刚收到6.5票息', branches=[dict(label=rating, children=[f'除息价值 ${value:.4f}']) for rating, value in [('A', 102.339136002), ('BBB', 99.020784711), ('BB', 95.690985618), ('B', 89.720001912), ('D', 40)]]),
            '每条分支是重估情景，不表示发生概率或先后顺序。存活状态只贴现剩余的6.5与106.5；违约按40回收。刚付出的6.5不能再计入除息价格。')
    for identifier, side, threshold, label in [('Q4-3', 'right', 461382.879503/10000, '右尾面积 1%：超越99% VaR'), ('Q4-9', 'left', -1100000/357815.594965, '左尾面积约 0.10553%：期末资不抵债')]:
        items[identifier]['chart']['tail'] = dict(side=side, threshold=threshold, label=label)
    loss_chart = items['Q4-3']['chart']
    standard_deviation = 198329.271667 / 10000
    loss_chart['series'][0]['values'] = [math.exp(-.5*(value/standard_deviation)**2)/(standard_deviation*math.sqrt(2*math.pi)) for value in loss_chart['x']]
    loss_chart['ylabel'] = '概率密度（每万美元）；面积才是概率'
