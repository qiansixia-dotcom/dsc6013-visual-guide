FORMULA_TEX = {
    'Q1-1': [r'P=\sum_{k=1}^{n}\frac{CF_k}{(1+y/m)^k}', r'P=c\frac{1-(1+r)^{-n}}{r}+F(1+r)^{-n}', r'\text{票息率}>y\ \Longrightarrow\ P>F'],
    'Q1-2': [r'P=\frac{F}{(1+y/m)^{mT}}', r'y=m\left[\left(\frac FP\right)^{1/(mT)}-1\right]', r'D_{\mathrm{Mac}}=T,\quad D_{\mathrm{mod}}=\frac{T}{1+y/m}'],
    'Q1-3': [r'c=\frac{F\times\text{票息率}}m,\quad n=mT', r'\mathrm{EAR}=\left(1+\frac{y_{\mathrm{nom}}}{m}\right)^m-1', r'r=(1+\mathrm{EAR})^{1/m}-1'],
    'Q1-4': [r'\mathrm{PV}(CF_t)=CF_te^{-rt},\quad P=\sum_t\mathrm{PV}(CF_t)', r'\mathrm{EAR}=e^r-1', r'r=\ln(1+\mathrm{EAR})'],
    'Q1-5': [r'P=\sum_{t=1}^T\frac{c_t}{(1+y)^t}+\frac{F}{(1+y)^T}', r'c_t=F\times\text{该年票息率}'],
    'Q1-6': [r'f(y)=\sum_{k=1}^n\frac{CF_k}{(1+y/m)^k}-P_{\mathrm{market}}=0', r'N=3,\quad PV=-950,\quad PMT=60,\quad FV=1000'],
    'Q2-1': [r'r=\frac ym,\quad t_k=\frac km,\quad n=mT', r'DF_k=(1+y/m)^{-k},\quad PV_k=CF_kDF_k', r'P_0=\sum_kPV_k,\quad w_k=\frac{PV_k}{P_0}'],
    'Q2-2': [r'w_k=\frac{PV_k}{P_0},\quad\sum_kw_k=1', r'D_{\mathrm{Mac}}=\sum_k\frac kmw_k', r'0<D_{\mathrm{Mac}}<T'],
    'Q2-3': [r'D_{\mathrm{mod}}=\frac{D_{\mathrm{Mac}}}{1+y/m}', r'D_{\mathrm{mod}}=-\frac1P\frac{\partial P}{\partial y}'],
    'Q2-4': [r'\frac{\Delta P}{P}\approx-D_{\mathrm{mod}}\Delta y', r'\Delta P\approx-P_0D_{\mathrm{mod}}\Delta y', r'\mathrm{DV01}\approx P_0D_{\mathrm{mod}}\times0.0001'],
    'Q2-5': [r'\widehat D_{\mathrm{mod}}=\frac{P_--P_+}{2P_0\Delta y}', r'P_-=P(y_0-\Delta y),\quad P_+=P(y_0+\Delta y)'],
    'Q3-1': [r'C=\frac1{P_0}\frac{\partial^2P}{\partial y^2}', r'C=\frac{\sum_k k(k+1)PV_k}{P_0m^2(1+y/m)^2}', r'\frac{\Delta P}P\approx-D_{\mathrm{mod}}\Delta y+\frac12C(\Delta y)^2'],
    'Q3-2': [r'\widehat C=\frac{P_-+P_+-2P_0}{P_0(\Delta y)^2}', r'\frac{P_-+P_+}2-P_0\approx\frac12P_0C(\Delta y)^2'],
    'Q3-3': [r'\frac{\Delta P}P\approx-D_{\mathrm{mod}}\Delta y', r'\frac{\Delta P}P\approx-D_{\mathrm{mod}}\Delta y+\frac12C(\Delta y)^2', r'P_{\mathrm{new}}\approx P_0\left[1-D_{\mathrm{mod}}\Delta y+\frac12C(\Delta y)^2\right]'],
    'Q3-4': [r'P_{\mathrm{true}}-P_{\mathrm{duration}}\approx\frac12P_0C(\Delta y)^2', r'\text{一阶模型误差}=O\!\left((\Delta y)^2\right)', r'C>0\ \Longrightarrow\ \frac12C(\Delta y)^2\ge0'],
    'Q4-1': [r'x_i=\text{股数}\times\text{股价},\quad A=\sum_ix_i', r'E=A-L,\quad\Delta E=\Delta A\quad(\Delta L=0)', r'r_E=\frac AEr_A'],
    'Q4-2': [r'\sigma_p^2=w_A^2\sigma_A^2+w_B^2\sigma_B^2+2w_Aw_B\rho\sigma_A\sigma_B', r'\operatorname{Cov}(r_A,r_B)=\rho\sigma_A\sigma_B', r'\sigma_p^2=\boldsymbol{w}^{\mathsf T}\Sigma\boldsymbol{w}'],
    'Q4-3': [r'\operatorname{VaR}_{\alpha,T}=z_\alpha A\sigma_p\sqrt T', r'\operatorname{VaR}_\alpha=\mu_L+z_\alpha\sigma_L', r'\Pr(\mathrm{Loss}>\operatorname{VaR}_{0.99})\approx1\%'],
    'Q4-4': [r'\text{风险占比}=\frac{\operatorname{VaR}}E', r'\text{警戒额}=20\%\times E'],
    'Q4-5': [r'\operatorname{MVaR}_i=\frac{\partial\operatorname{VaR}}{\partial x_i}=z\sqrt T\frac{\operatorname{Cov}(r_i,r_p)}{\sigma_p}', r'\operatorname{Cov}(r_A,r_p)=w_A\sigma_A^2+w_B\rho\sigma_A\sigma_B', r'\frac{\partial\operatorname{VaR}}{\partial w_i}=V\operatorname{MVaR}_i'],
    'Q4-6': [r'\operatorname{CVaR}_i=x_i\operatorname{MVaR}_i', r'\sum_i\operatorname{CVaR}_i=\operatorname{VaR}', r'\text{风险占比}_i=\frac{\operatorname{CVaR}_i}{\operatorname{VaR}}'],
    'Q4-7': [r'\Delta\operatorname{VaR}\approx\sum_i\operatorname{MVaR}_i\Delta x_i', r'\text{风险减少}\approx\operatorname{MVaR}_i\times\text{出售金额}'],
    'Q4-8': [r'\begin{aligned}\sigma_{\mathrm{stress}}^2={}&w_A^2(0.04)^2+w_B^2(0.02)^2\\&+2w_Aw_B(0.9)(0.04)(0.02)\end{aligned}', r'\operatorname{VaR}_{\mathrm{stress}}=z_{0.99}A\sigma_{\mathrm{stress}}\sqrt{10}'],
    'Q4-9': [r'E_T<0\ \Longleftrightarrow\ \Delta A_T<-E_0', r'\Pr(E_T<0)=\Phi\!\left(-\frac{E_0}{A_0\sigma_{\mathrm{stress}}\sqrt T}\right)'],
    'Q4-10': [r'\operatorname{VaR}_\alpha=\inf\{\ell:\Pr(\mathrm{Loss}\le\ell)\ge\alpha\}', r'\operatorname{ES}_\alpha=\mathbb E[\mathrm{Loss}\mid\mathrm{Loss}>\operatorname{VaR}_\alpha]', r'\operatorname{ES}_\alpha=\frac{\sigma_L\phi(z_\alpha)}{1-\alpha}'],
    'Q5-1': [r'EL=PD\times LGD\times EAD', r'NI=\big[(r_L-FTP+Fee-OPEX)EAD-EL\big](1-\tau)', r'CaR=EAD\times D\times\Delta R,\quad RAROC=\frac{NI}{CaR}\ge h'],
    'Q5-2': [r'NI_{\mathrm{req}}=h\times CaR', r'LGD_{\max}=\frac{G-\dfrac{h\,CaR}{1-\tau}}{PD\times EAD}'],
    'Q5-3': [r'D_{\max}=\frac{NI}{h\times EAD\times\Delta R}', r'D\le D_{\max}\ \Longrightarrow\ \frac{NI}{EAD\times D\times\Delta R}\ge h'],
    'Q5-4': [r'X_{\min}=\max\!\left(0,\frac{h\,CaR-NI}{1-\tau}\right)', r'\frac{NI+X_{\min}(1-\tau)}{CaR}\ge h\quad\text{有正缺口时取等号}'],
    'Q6-1': [r'D_t=(1+S_{\mathrm{RF},t})^{-t},\quad B_t=(1+S_{\mathrm{BBB},t})^{-t}', r'cp_1=\frac{1-B_1/D_1}{1-R}', r'B_2=D_2(1-cp_2)+R\big[D_1cp_1+D_2(cp_2-cp_1)\big]'],
    'Q6-2': [r'p(1,2)=\frac{cp_2-cp_1}{1-cp_1}', r'1-cp_2=(1-cp_1)\big[1-p(1,2)\big]', r'cp_t=1-\prod_{j=1}^t(1-p_j)'],
    'Q6-3': [r'p_{ij}\ge0,\quad\sum_jp_{ij}=1', r'p_{\mathrm{BBB},\mathrm{BBB}}=1-p_A-p_{BB}-p_B-p_D'],
    'Q6-4': [r'(1+S_1)(1+f_{1,t})^{t-1}=(1+S_t)^t', r'f_{1,2}=\frac{(1+S_2)^2}{1+S_1}-1', r'f_{1,3}=\sqrt{\frac{(1+S_3)^3}{1+S_1}}-1'],
    'Q6-5': [r'V_1(r)=\frac{6.5}{1+f_{1,2,r}}+\frac{106.5}{(1+f_{1,3,r})^2}', r'V_1(D)=F\times R=40'],
    'Q6-6': [r'EL^{\mathbb P}=EAD\times LGD\times PD^{\mathbb P}', r'\mathrm{Price}_0=\mathbb E^{\mathbb Q}[\text{贴现后的未来支付}]', r'\sum_jp_{ij}=1\quad\not\Rightarrow\quad\text{完成P与Q的一致校准}'],
    'Q6-7': [r'\Delta EL=EAD\times LGD\times\Delta PD', r'PD^{\mathbb Q}>PD^{\mathbb P}\quad\text{常见倾向，非必然}', r'\operatorname{VaR}_\alpha=\text{Loss分布的}\alpha\text{分位数}'],
}


def attach_math_notation(questions):
    if set(FORMULA_TEX)!={question['id'] for question in questions}:
        raise ValueError('数学排版与题目覆盖不一致')
    for question in questions:
        formulas=question['knowledge']['formulas']
        tex=FORMULA_TEX[question['id']]
        if len(formulas)!=len(tex):
            raise ValueError(f"{question['id']}数学公式数量不一致")
        for formula,expression in zip(formulas,tex):
            formula['tex']=expression
