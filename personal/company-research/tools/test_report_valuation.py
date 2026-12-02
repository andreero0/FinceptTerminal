"""Independent checker accepts separately calculated outputs and rejects timing errors."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
from check_report_valuation import check_report, recompute

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('live_valuation',ROOT/'fincept-qt/scripts/fincept_mcp/research_valuation.py')
calculator=importlib.util.module_from_spec(spec);spec.loader.exec_module(calculator)


def inputs(method='enterprise_fcff'):
    values={'method':method,'valuation_date':'2026-11-11','currency':'USD','amount_unit':'millions','annual_cash_flows':[-50,20,40,60,80],
            'discount_rate':0.12,'share_count':100000000,'share_basis':'100 million actual fully diluted shares; fixture only',
            'terminal_value':{'method':'enterprise_exit_multiple','metric':'ebitda','metric_amount':100,'multiple':12},
            'sources':['S05 table fixture'],'assumptions':['Synthetic test scenario, not an investment forecast']}
    prefix='current_' if method=='enterprise_fcff' else 'terminal_'
    values.update({prefix+'cash':300,prefix+'debt':100,prefix+'other_claims':10});return values


def report(args,output=None):
    return '```valuation-inputs\n'+json.dumps({'scenario':'Synthetic','inputs':args,'reported_output':output or calculator.calculate(args)})+'\n```\n'


class ValuationCheck(unittest.TestCase):
    def test_methods_units_and_periods(self):
        for method in ['enterprise_fcff','equity_exit_wealth']:
            for unit in ['units','thousands','millions','billions']:
                with self.subTest(method=method,unit=unit):
                    args=inputs(method);args['amount_unit']=unit;result=check_report(report(args));self.assertEqual(result['status'],'arithmetic_matched',result)
    def test_perpetuity(self):
        args=inputs();args['terminal_value']={'method':'perpetuity_growth','next_year_fcff':100,'growth_rate':0.03}
        self.assertEqual(check_report(report(args))['status'],'arithmetic_matched')
    def test_valid_negative_growth_above_minus_one(self):
        args=inputs();args['terminal_value']={'method':'perpetuity_growth','next_year_fcff':100,'growth_rate':-.995}
        self.assertEqual(check_report(report(args))['status'],'arithmetic_matched')
    def test_terminal_cash_must_be_discounted(self):
        args=inputs('equity_exit_wealth');output=calculator.calculate(args)
        output['cash_debt_bridge']['present_value']=190
        self.assertEqual(check_report(report(args,output))['status'],'failed')
    def test_mismatched_output_fields_fail(self):
        for key,value in [('per_share',999),('share_count',100),('amount_scale',1),('equity_value',999),('valuation_date','2026-12-31')]:
            with self.subTest(key=key):
                args=inputs();output=calculator.calculate(args);output[key]=value
                self.assertEqual(check_report(report(args,output))['status'],'failed')
    def test_wrong_period_date_and_interim_loss_fail(self):
        args=inputs();output=calculator.calculate(args);output['periods'][0]['present_value']=0
        self.assertEqual(check_report(report(args,output))['status'],'failed')
        output=calculator.calculate(args);output['periods'][-1]['payment_date']='2031-12-31'
        self.assertEqual(check_report(report(args,output))['status'],'failed')
    def test_mixed_bridge_and_bad_metric_rejected(self):
        for field,value in [('terminal_cash',20),('share_count',0),('annual_cash_flows',[])]:
            args=inputs();args[field]=value
            with self.assertRaises(ValueError):recompute(args)
        args=inputs();args['terminal_value']['metric']='earnings'
        with self.assertRaises(ValueError):recompute(args)
    def test_no_model_is_not_a_pass(self):
        self.assertEqual(check_report('Intrinsic value withheld because forecasts cannot be supported.')['status'],'not_provided')
    def test_leap_anniversary(self):
        args=inputs();args['valuation_date']='2024-02-29';self.assertEqual(check_report(report(args))['status'],'arithmetic_matched')
        self.assertEqual(recompute(args)['periods'][0]['payment_date'],'2025-02-28')

if __name__=='__main__':unittest.main()
