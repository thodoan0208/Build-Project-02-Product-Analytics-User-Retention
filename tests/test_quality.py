import unittest
from src.pipeline import build,export
class Quality(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.con=build()
    @classmethod
    def tearDownClass(cls): cls.con.close()
    def q(self,s): return self.con.execute(s).fetchone()[0]
    def test_fk(self): self.assertEqual(self.con.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_first_open(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM (SELECT u.user_id FROM dim_user u LEFT JOIN fact_events e ON u.user_id=e.user_id AND e.event_name='first_open' GROUP BY u.user_id HAVING COUNT(e.event_id)!=1)"),0)
    def test_event_time(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM fact_events e JOIN dim_user u ON e.user_id=u.user_id WHERE e.event_date<u.install_date OR DATE(e.event_timestamp/1000000,'unixepoch')!=e.event_date"),0)
    def test_unique_sessions(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM (SELECT session_id FROM fact_events WHERE event_name='session_start' GROUP BY session_id HAVING COUNT(*)!=1)"),0)
    def test_milestones(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM v_user_milestones WHERE paid>trial OR trial>activation OR activation>onboard OR onboard>installs'),0)
        self.assertEqual(self.q('SELECT SUM(paid) FROM v_user_milestones'),self.q('SELECT COUNT(*) FROM fact_subscriptions'))
    def test_mature_funnel(self):
        self.assertEqual(self.q('SELECT SUM(installs) FROM v_funnel'),self.q("SELECT COUNT(*) FROM dim_user WHERE install_date<='2026-11-16'"))
    def test_retention_bounds(self): self.assertEqual(self.q('SELECT COUNT(*) FROM v_retention WHERE retained_users>eligible_users OR retained_users<0'),0)
    def test_retention_eligibility(self):
        for age in [1,7,30]:
            self.assertEqual(self.q(f'SELECT SUM(eligible_users) FROM v_retention WHERE age_day={age}'),self.q(f'SELECT COUNT(*) FROM v_user_milestones WHERE observed_days>={age}'))
    def test_retention_independent(self):
        for day in [1,7,30]:
            self.assertEqual(self.q(f'SELECT SUM(retained_users) FROM v_retention WHERE age_day={day}'),self.q(f"SELECT COUNT(DISTINCT e.user_id) FROM fact_events e JOIN dim_user u ON u.user_id=e.user_id WHERE e.event_name='session_start' AND julianday(e.event_date)-julianday(u.install_date)={day}"))
    def test_spend(self): self.assertEqual(self.q('SELECT SUM(spend_cents) FROM v_acquisition'),self.q('SELECT SUM(spend_cents) FROM fact_ads_daily'))
    def test_install_count(self): self.assertEqual(self.q('SELECT SUM(installs) FROM v_acquisition'),self.q('SELECT COUNT(*) FROM dim_user'))
    def test_revenue(self): self.assertEqual(self.q('SELECT SUM(net_cents) FROM v_daily_commerce'),self.q('SELECT SUM(gross_cents-refund_cents) FROM fact_transactions'))
    def test_payment_link(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM fact_transactions t LEFT JOIN fact_subscriptions s ON s.subscription_id=t.subscription_id WHERE (t.transaction_type='one_time_purchase' AND t.subscription_id!=0) OR (t.transaction_type!='one_time_purchase' AND (s.subscription_id IS NULL OR s.user_id!=t.user_id OR t.transaction_date<s.start_date OR t.transaction_date>=s.end_date_exclusive OR t.gross_cents!=s.monthly_price_cents))"),0)
    def test_initial_payment(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM (SELECT s.subscription_id FROM fact_subscriptions s LEFT JOIN fact_transactions t ON t.subscription_id=s.subscription_id AND t.transaction_type='subscription_initial' AND t.transaction_date=s.start_date GROUP BY s.subscription_id HAVING COUNT(t.transaction_id)!=1)"),0)
    def test_mrr(self):
        self.assertEqual(self.q("SELECT SUM(mrr_cents) FROM v_daily_mrr WHERE date_key='2026-11-30'"),self.q("SELECT SUM(monthly_price_cents) FROM fact_subscriptions WHERE start_date<='2026-11-30' AND end_date_exclusive>'2026-11-30'"))
    def test_paid_coverage(self):
        self.assertEqual(self.q('SELECT COUNT(*) FROM fact_ads_daily'),91*3)
        self.assertEqual(self.q('SELECT COUNT(*) FROM v_acquisition WHERE is_paid=1 AND (clicks<installs OR spend_cents<=0)'),0)
        self.assertEqual(self.q('SELECT COUNT(*) FROM v_acquisition WHERE is_paid=0 AND spend_cents!=0'),0)
    def test_spine(self): self.assertEqual(self.q('SELECT COUNT(*) FROM v_acquisition'),91*5)
    def test_queries(self): export(self.con)
if __name__=='__main__': unittest.main()
