/*----------------------------------------------------------------------------
  File: customer_rfm_clv_scoring.sas
  Purpose: SAS batch pipeline for customer RFM aggregation, quintile ranking,
           and historical/projected Customer Lifetime Value (CLV) estimation.
----------------------------------------------------------------------------*/

%let RAW_CSV = data/raw/synthetic_retail_transactions.csv;
%let OUT_DIR = data/processed;
%let GROSS_MARGIN = 0.28;
%let ANNUAL_CHURN_RATE = 0.22;

proc import datafile="&RAW_CSV."
    out=work.transactions
    dbms=csv replace;
    guessingrows=max;
run;

proc sql;
    select max(order_date) into :max_date trimmed
    from work.transactions;

    create table work.customer_summary as
    select
        customer_id,
        &max_date. - max(order_date) + 1 as recency_days,
        count(distinct order_id) as frequency,
        sum(order_value) as monetary_value format=comma14.2,
        mean(order_value) as avg_order_value format=comma10.2
    from work.transactions
    group by customer_id;
quit;

/* Quintile ranking: R reversed so 5 = most recent */
proc rank data=work.customer_summary groups=5 out=work.rfm_ranked;
    var frequency monetary_value;
    ranks f_rank m_rank;
run;

proc sort data=work.rfm_ranked;
    by descending recency_days;
run;

proc rank data=work.rfm_ranked groups=5 out=work.rfm_scored;
    var recency_days;
    ranks r_inv;
run;

data work.clv_output;
    set work.rfm_scored;
    r_score = 5 - r_inv;
    f_score = f_rank + 1;
    m_score = m_rank + 1;

    /* Simple CLV = (AOV * Annual Frequency * Gross Margin) / Churn Rate */
    clv_estimate = (avg_order_value * frequency * &GROSS_MARGIN.) / &ANNUAL_CHURN_RATE.;
    format clv_estimate comma14.2;

    length segment $24;
    if r_score >= 4 and f_score >= 4 and m_score >= 4 then segment = 'Champions';
    else if r_score >= 3 and f_score >= 4 then segment = 'Loyal Customers';
    else if r_score >= 4 and f_score in (2, 3) then segment = 'Potential Loyalists';
    else if r_score = 2 and f_score >= 3 then segment = 'At Risk';
    else if r_score = 1 and f_score >= 4 then segment = 'Cannot Lose Them';
    else segment = 'Hibernating / Other';
run;

proc tabulate data=work.clv_output format=comma14.2;
    class segment;
    var monetary_value clv_estimate;
    table segment all='Total',
          (monetary_value='Revenue' clv_estimate='CLV') * (n='Customers' mean='Avg' sum='Total');
run;

proc export data=work.clv_output
    outfile="&OUT_DIR./sas_rfm_clv_output.csv"
    dbms=csv replace;
run;
