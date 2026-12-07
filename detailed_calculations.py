def attach_details(questions, context):
    items = {question['id']: question for question in questions}
    present = context['present']
    weights = context['weights']
    times = context['times']
    price = context['p0']
    for identifier in ['Q2-1', 'Q2-2', 'Q3-1']:
        rows = []
        for index, (time, value, weight) in enumerate(zip(times, present, weights), 1):
            amount = 103 if index == 6 else 3
            if identifier == 'Q3-1':
                calculation = f'{index}×({index}+1)×{value:.9f} = {index*(index+1)*value:.9f}'
                reason = '先算现值，再乘k(k+1)，最后把六项全部加起来。'
            elif identifier == 'Q2-2':
                calculation = f'w={value:.9f}/{price:.9f}={weight:.9f}；{time}×w={time*weight:.9f}年'
                reason = '这一笔给加权平均时间贡献多少：时间（年）乘现值占比。'
            else:
                calculation = f'{amount}/1.025^{index} = {value:.9f}美元'
                reason = f'第{index}个半年，在{time}年收到{amount}美元。'
            rows.append(dict(title=f'第{index}期 · {time}年', calculation=calculation, reason=reason))
        if identifier == 'Q3-1':
            numerator = sum(index*(index+1)*value for index,value in enumerate(present,1))
            denominator = price*4*1.025**2
            rows.append(dict(title='把六项加总，再除分母', calculation=f'{numerator:.9f} / ({price:.9f}×4×1.025²) = {numerator:.9f}/{denominator:.9f} = {context["convexity"]:.9f}年²', reason='分子来自上面六项，不是直接凭公式跳到答案；使用未舍入数据计算。'))
        items[identifier]['expandedCalculation'] = rows
    for identifier in ['Q4-2', 'Q4-5']:
        wa, wb = context['wa'], context['wb']
        if identifier == 'Q4-2':
            first, second, cross = (wa*.015)**2, (wb*.02)**2, 2*wa*wb*.4*.015*.02
            rows = [dict(title='各自波动的两项', calculation=f'(17/41×0.015)²={first:.12f}；(24/41×0.02)²={second:.12f}', reason='先平方得到方差项，不能与波动率直接相加。'), dict(title='再算共同涨跌的交叉项', calculation=f'2×17/41×24/41×0.4×0.015×0.02={cross:.12f}', reason='相关系数0.4决定联动部分。'), dict(title='三项相加后开方', calculation=f'√({first:.12f}+{second:.12f}+{cross:.12f})={context["sig"]:.9f}={context["sig"]*100:.6f}%', reason='开方前是方差，开方后才是日波动率。')]
        else:
            rows=[]
            for label, expression, covariance, result in [('A','(17/41)×0.015²+(24/41)×0.4×0.015×0.02',context['cov_a'],context['marginal_a']), ('B','(24/41)×0.02²+(17/41)×0.4×0.015×0.02',context['cov_b'],context['marginal_b'])]:
                rows.append(dict(title=f'股票{label}：先算协方差',calculation=f'{expression}={covariance:.12f}',reason='一个是本资产贡献，一个是与另一只资产的联动贡献。'))
                rows.append(dict(title=f'股票{label}：换成每美元边际VaR',calculation=f'2.326347874×√10×{covariance:.12f}/{context["sig"]:.12f}={result:.9f}',reason='单位是每增加1美元头寸带来的VaR美元增量，不是百分比持仓权重。'))
        items[identifier]['expandedCalculation']=rows
