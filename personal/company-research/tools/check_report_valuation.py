#!/usr/bin/env python3
"""Independently recompute report valuation-inputs blocks with Decimal arithmetic.
Read-only: python check_report_valuation.py /absolute/path/Report.md
No network, forecasts, source verification or imports from the live calculator.
Exit 0 arithmetic matched; 1 mismatch/invalid; 2 no machine-checkable model.
"""
import argparse
import datetime
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import re

SCALE = {'units': 1, 'thousands': 1000, 'millions': 1000000, 'billions': 1000000000}


def number(value, name, minimum=None, maximum=10**18):
    if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value):
        raise ValueError(name+' must be a finite numeric value')
    result=Decimal(str(value))
    if (minimum is not None and result<minimum) or result>maximum:raise ValueError(name+' outside supported bounds')
    return result


def recompute(inputs):
    """Separate formula implementation; matching arithmetic does not validate assumptions."""
    common={'method','valuation_date','currency','amount_unit','annual_cash_flows','discount_rate','share_count','share_basis','sources','assumptions','terminal_value'}
    method=inputs.get('method')
    if method not in {'enterprise_fcff','equity_exit_wealth'}:raise ValueError('Unsupported method')
    prefix='current_' if method=='enterprise_fcff' else 'terminal_'
    bridge_keys={prefix+x for x in ['cash','debt','other_claims']}
    if set(inputs)!=common|bridge_keys:raise ValueError('Missing or unsupported valuation input fields; current and terminal bridges cannot be mixed')
    start=datetime.date.fromisoformat(inputs['valuation_date'])
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',inputs['valuation_date']):raise ValueError('Invalid valuation date')
    if not re.fullmatch('[A-Z]{3}',str(inputs['currency'])):raise ValueError('Invalid currency')
    if inputs['amount_unit'] not in SCALE:raise ValueError('Unsupported amount unit')
    for key in ['sources','assumptions']:
        if not isinstance(inputs[key],list) or not inputs[key] or not all(isinstance(v,str) and v.strip() for v in inputs[key]):raise ValueError(key+' must be explicit')
    if not isinstance(inputs['share_basis'],str) or not inputs['share_basis'].strip():raise ValueError('Share basis must be explicit')
    shares=number(inputs['share_count'],'share_count',0)
    if not shares:raise ValueError('Share count must be positive')
    flows=inputs['annual_cash_flows']
    if not isinstance(flows,list) or not 1<=len(flows)<=50:raise ValueError('Explicit 1..50 annual cash flows required')
    rate=number(inputs['discount_rate'],'discount_rate',0,1)
    periods=[]
    for year,amount in enumerate(flows,1):
        day=start.day
        while True:
            try:payment=datetime.date(start.year+year,start.month,day);break
            except ValueError:
                if day<28:raise
                day-=1
        factor=Decimal(1)/(Decimal(1)+rate)**year
        cash=number(amount,'cash flow',-10**18)
        periods.append({'year':year,'payment_date':payment.isoformat(),'cash_flow':cash,'discount_factor':factor,'present_value':cash*factor})
    terminal=inputs['terminal_value'];terminal_method=terminal.get('method');terminal_result={}
    if terminal_method=='perpetuity_growth':
        if method!='enterprise_fcff' or set(terminal)!={'method','next_year_fcff','growth_rate'}:raise ValueError('Invalid perpetuity method or fields')
        growth=number(terminal['growth_rate'],'growth_rate',-1,1)
        if growth<=-1 or growth>=rate:raise ValueError('Terminal growth must be below discount rate')
        value=number(terminal['next_year_fcff'],'next_year_fcff',0)/(rate-growth)
    elif terminal_method=='enterprise_exit_multiple':
        if set(terminal)!={'method','metric','metric_amount','multiple'} or terminal['metric'] not in {'fcff','ebitda','ebit','revenue'}:raise ValueError('An enterprise multiple requires an operating metric')
        value=number(terminal['metric_amount'],'metric_amount',0)*number(terminal['multiple'],'multiple',0,1000)
    else:raise ValueError('Unsupported terminal method')
    factor=periods[-1]['discount_factor']
    terminal_result.update(year=len(flows),payment_date=periods[-1]['payment_date'],enterprise_value=value,enterprise_value_present_value=value*factor,discount_factor=factor)
    cash,debt,other=[number(inputs[prefix+x],prefix+x,0) for x in ['cash','debt','other_claims']]
    net=cash-debt-other
    pv_flows=sum(p['present_value'] for p in periods)
    bridge={'cash':cash,'debt':debt,'other_claims':other,'net_cash_less_claims':net}
    if method=='enterprise_fcff':
        operating=pv_flows+value*factor;equity=operating+net
        bridge.update(timing='valuation_date',date=start.isoformat(),present_value=net)
    else:
        operating=None;equity=pv_flows+(value+net)*factor
        bridge.update(timing='terminal_date',date=periods[-1]['payment_date'],present_value=net*factor)
        terminal_result.update(equity_value=value+net,equity_value_present_value=(value+net)*factor)
    return {'status':'calculated_from_unverified_assumptions','method':method,'valuation_date':start.isoformat(),
            'currency':inputs['currency'],'amount_unit':inputs['amount_unit'],'amount_scale':SCALE[inputs['amount_unit']],
            'share_count':shares,'share_basis':inputs['share_basis'],'discount_rate':rate,'horizon_years':len(flows),
            'periods':periods,'annual_cash_flows_present_value':pv_flows,'terminal':terminal_result,
            'cash_debt_bridge':bridge,'operating_enterprise_value':operating,'equity_value':equity,
            'per_share':equity*SCALE[inputs['amount_unit']]/shares}


def compare(expected,reported,path='reported_output'):
    failures=[]
    if isinstance(expected,dict):
        if not isinstance(reported,dict):return [path+' must be an object']
        for key,value in expected.items():
            if key not in reported:failures.append(path+'.'+key+' is missing')
            else:failures.extend(compare(value,reported[key],path+'.'+key))
    elif isinstance(expected,list):
        if not isinstance(reported,list) or len(reported)!=len(expected):return [path+' has an incorrect period count']
        for i,value in enumerate(expected):failures.extend(compare(value,reported[i],path+'['+str(i)+']'))
    elif isinstance(expected,(Decimal,int)):
        try:actual=number(reported,path,minimum=-10**30,maximum=10**30)
        except (ValueError,OverflowError):return [path+' is not a finite number']
        # Unrounded calculator output should agree; prose tables may be rounded separately.
        if abs(Decimal(expected)-actual)>max(Decimal('1e-9'),abs(Decimal(expected))*Decimal('1e-10')):failures.append(path+' arithmetic mismatch')
    elif reported!=expected:failures.append(path+' value mismatch')
    return failures


def check_report(text):
    blocks=re.findall(r'^```valuation-inputs\s*\n(.*?)^```\s*$',text,re.M|re.S)
    if not blocks:return {'status':'not_provided','scenarios':[],'limitation':'No machine-checkable valuation model was supplied. This is not a valuation pass.'}
    if len(blocks)>100:raise ValueError('Too many valuation blocks')
    checks=[]
    for index,block in enumerate(blocks,1):
        name='block '+str(index)
        try:
            record=json.loads(block);name=record.get('scenario',name)
            if not isinstance(name,str) or not name.strip():raise ValueError('Scenario name is required')
            with localcontext() as ctx:
                ctx.prec=60
                expected=recompute(record['inputs']);failures=compare(expected,record['reported_output'])
            checks.append({'scenario':name,'status':'failed' if failures else 'arithmetic_matched','failures':failures,
                           'recomputed_per_share':str(expected['per_share']),'recomputed_equity_value':str(expected['equity_value'])})
        except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as exc:
            checks.append({'scenario':name,'status':'failed','failures':[str(exc)]})
    return {'status':'failed' if any(x['status']=='failed' for x in checks) else 'arithmetic_matched','scenarios':checks,
            'limitation':'Independent decimal arithmetic only. Source inputs, forecast credibility, accounting/dilution, prose-table consistency and investment suitability still require review.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('report',type=Path);args=parser.parse_args()
    if args.report.stat().st_size>32*1024*1024:raise ValueError('Report exceeds 32 MiB')
    result=check_report(args.report.read_text());print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['status']=='arithmetic_matched' else 2 if result['status']=='not_provided' else 1)

if __name__=='__main__':main()
