* ============================================================
* Replication do-file | Nature Human Behaviour submission
* Project: Firearm regulations and firearm mortality in the United States, 1999-2024
* Data : US states, 1999-2024 (50 states + DC)
* Requirements: reghdfe, estout (eststo / esttab)
* Usage: place data_1999_2024.dta and age.dta in ./data/, or edit `datadir' below
* ============================================================

local datadir "data"



use "`datadir'/data_1999_2024.dta", clear


/*
Age groups (five categories): children/adolescents (0-17), young adults (18-24), adults (25-44), middle-aged (45-64), older adults (65+)
children_adolescents_0_17	0–17
young_adults_18_24	18–24
adults_25_44	25–44
middle_aged_45_64	45–64
older_adults_65_plus	65+
*/

merge 1:1 State year using "`datadir'/age.dta"

*merge 1:1 State year using "`datadir'/data_mortality_1999_2024.dta" 

// Variable notes
* X: stock            cumulative stock of firearm laws
* Y: deaths_total    firearm deaths, total
* C:

sum stock stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period stock_hl_both stock_hl_handgun stock_hl_longgun stock_eff_permissive stock_eff_restrictive lndeaths_total lndeaths_male lndeaths_female ln_age_0_17 ln_age_18_24 ln_age_25_44 ln_age_45_64 ln_age_65_plus ln_race_white ln_race_black ln_race_aian ln_race_asian_pi ln_deaths_unintentional ln_deaths_suicide ln_deaths_homicide ln_deaths_undetermined ln_deaths_legal_intervention ln_deaths_terrorism poverty_rate unemp_rate pop_density pct_black lnincome

* Independent variables: policy stock by legal subcategory (20) and firearm type
/*
variable	             English description
stock	                 cumulative stock of firearm laws (all types)
stock_enacted	        cumulative laws enacted or modified (excluding repeals)
stock_repeal	        cumulative laws repealed

stock_bg_checks          cumulative stock, legal subcategory: background checks
stock_ccw	             cumulative stock, legal subcategory: carrying a concealed weapon (ccw)
stock_castle	         cumulative stock, legal subcategory: castle doctrine
stock_child_access	     cumulative stock, legal subcategory: child access laws
stock_dealer_lic	     cumulative stock, legal subcategory: dealer license
stock_dv_removal	     cumulative stock, legal subcategory: firearm removal at scene of domestic violence
stock_sales_restr        cumulative stock, legal subcategory: firearm sales restrictions
stock_k12	             cumulative stock, legal subcategory: firearms in K-12 educational settings
stock_college	         cumulative stock, legal subcategory: firearms in college/university
stock_trafficking	     cumulative stock, legal subcategory: gun trafficking
stock_preemption	     cumulative stock, legal subcategory: local laws preempted by state
stock_min_age	         cumulative stock, legal subcategory: minimum age
stock_open_carry	     cumulative stock, legal subcategory: open carry
stock_permit_purch	     cumulative stock, legal subcategory: permit to purchase
stock_prohib_poss	     cumulative stock, legal subcategory: prohibited possessor
stock_registration	     cumulative stock, legal subcategory: registration
stock_lost_stolen_rpt	 cumulative stock, legal subcategory: required reporting of lost or stolen firearms
stock_safety_training	 cumulative stock, legal subcategory: safety training required
stock_untraceable	     cumulative stock, legal subcategory: untraceable firearms
stock_wait_period	     cumulative stock, legal subcategory: waiting period

stock_hl_handgun	     cumulative stock, firearm type: handgun only
stock_hl_both	         cumulative stock, firearm type: handgun & long gun
stock_hl_longgun	     cumulative stock, firearm type: long gun only


stock_eff_permissive	 cumulative stock, policy attribute: Permissive
stock_eff_restrictive	 cumulative stock, policy attribute: Restrictive


stock_change_implement	 cumulative stock, change type: Implement
stock_change_modify	     cumulative stock, change type: Modify
stock_change_repeal	     cumulative stock, change type: Repeal
stock_change_seenote	 cumulative stock, change type: See note
*/

* Dependent variables: firearm deaths by total, sex, age, race and cause of death
/*
deaths_total
deaths_male
deaths_female
age_0_17 
age_18_24 
age_25_44 
age_45_64 
age_65_plus
race_white
race_black
race_aian
race_asian_pi
*/


* Control variables
/*
unemp_rate: unemployment rate; controls for economic cycles and labour-market shocks.
poverty_rate: poverty rate; controls for socioeconomic deprivation.
lnincome = log(median_hh_income); controls for income level.
pop_density: population density; controls for urbanisation and population agglomeration.
pct_black: share of Black population; controls for racial composition.
*/




*********************** 1.1 Baseline regression ***********************
* Forest plot for total and cause-specific outcomes

sum deaths_total deaths_male deaths_female
gen lndeaths_total= ln(deaths_total)
gen lndeaths_male= ln(deaths_male)
gen lndeaths_female= ln(1+deaths_female)


reghdfe lndeaths_total stock , absorb(state_code year) vce(r)
eststo m1	
reghdfe lndeaths_total stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year) vce(r)
eststo m2	
esttab m1 m2 using "1-baseline.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table1-baseline") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap

*********************** 1.2 Heterogeneity by sex ***********************

reghdfe lndeaths_male stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe lndeaths_female stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	

esttab m1 m2 using "2-sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap





*********************** 1.3 Heterogeneity by age ***********************

sum age_0_17 age_18_24 age_25_44 age_45_64 age_65_plus

foreach v of varlist age_0_17 age_18_24 age_25_44 age_45_64 age_65_plus {
    gen ln_`v' = ln(1+`v')
}

sum ln_age_0_17 ln_age_18_24 ln_age_25_44 ln_age_45_64 ln_age_65_plus	

reghdfe ln_age_0_17 stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1
reghdfe ln_age_18_24 stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_age_25_44 stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_age_45_64 stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_age_65_plus stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
esttab  m1 m2 m3 m4 m5 using "3-age.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table3-age") stats(N r2_a, labels("Observations" "Adj. R-squared")  fmt(0 3)) nogap


*********************** 1.4 Heterogeneity by race ***********************
/*
#   race_white       (White)
#   race_black      (Black or African American)
#   race_aian        (American Indian or Alaska Native)
#   race_asian_pi   (Asian or Pacific Islander; 2021-2024 = Asian + NHOPI combined)
*/

sum race_white race_black race_aian race_asian_pi

foreach v of varlist race_white race_black race_aian race_asian_pi {
    gen ln_`v' = ln(1+`v')
}
reghdfe ln_race_white stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_race_black stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_race_aian stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_race_asian_pi stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
esttab  m1 m2 m3 m4 using "4-race.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap

*********************** 1.5 Heterogeneity by cause of death ***********************
/*
#   deaths_unintentional  (Unintentional, W32-W34)
#   deaths_suicide         (Suicide, X72-X74)
#   deaths_homicide        (Homicide, X93-X95)
#   deaths_undetermined    (Undetermined intent, Y22-Y24)
#   deaths_legal_intervention   (Legal intervention, Y35.0)
#   deaths_terrorism       (Terrorism involving firearms, U01.4)
*/

sum deaths_unintentional deaths_suicide deaths_homicide deaths_undetermined deaths_legal_intervention deaths_terrorism
foreach v of varlist deaths_unintentional deaths_suicide deaths_homicide deaths_undetermined deaths_legal_intervention deaths_terrorism {
    gen ln_`v' = ln(1+`v')
}

sum ln_deaths_unintentional ln_deaths_suicide ln_deaths_homicide ln_deaths_undetermined ln_deaths_legal_intervention ln_deaths_terrorism

reghdfe ln_deaths_unintentional stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_deaths_suicide stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_deaths_homicide stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_deaths_undetermined stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
reghdfe ln_deaths_terrorism stock poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m6
esttab  m1 m2 m3 m4 m5 m6 using "5-death.reason.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap

*********************** Counterfactual analysis and policy effects ***********************


set more off

local controls "poverty_rate unemp_rate pop_density pct_black lnincome"

local y_vars      "lndeaths_total lndeaths_male lndeaths_female ln_age_0_17 ln_age_18_24 ln_age_25_44 ln_age_45_64 ln_age_65_plus ln_race_white ln_race_black ln_race_aian ln_race_asian_pi ln_deaths_unintentional ln_deaths_suicide ln_deaths_homicide ln_deaths_undetermined ln_deaths_legal_intervention ln_deaths_terrorism"

local actual_vars "deaths_total   deaths_male   deaths_female   age_0_17   age_18_24   age_25_44   age_45_64   age_65_plus   race_white   race_black   race_aian   race_asian_pi   deaths_unintentional   deaths_suicide   deaths_homicide   deaths_undetermined   deaths_legal_intervention   deaths_terrorism"

local export_list "state_code year stock"

local n_vars : word count `y_vars'

forvalues i = 1/`n_vars' {
	
	* Extract current variable names
	local y        : word `i' of `y_vars'
	local actual_y : word `i' of `actual_vars'
	
	di "Computing `y' (observed variable: `actual_y') ..."
	
	* 1. Run baseline regression
	quietly reghdfe `y' stock `controls', absorb(state_code year) vce(r)
	
	* 2. Extract the coefficient
	scalar b_`y' = _b[stock]
	
	* 3. Compute counterfactual values (using original variables; no exp transformation)
	* Formula: f = observed * exp(-b * stock)
	quietly gen f_`y' = `actual_y' * exp(-b_`y' * stock)
	
	* 4. Compute policy effects
	* Formula: effect = (observed - counterfactual) / counterfactual
	quietly gen eff_`y' = (`actual_y' - f_`y') / f_`y'
}


sum eff_lndeaths_total eff_ln_deaths_suicide
di "Total deaths - mean policy effect: " r(mean)
di "Suicide - mean policy effect: " r(mean)
preserve 
keep state_code year stock deaths_total   deaths_male   deaths_female   age_0_17   age_18_24   age_25_44   age_45_64   age_65_plus   race_white   race_black   race_aian   race_asian_pi   deaths_unintentional   deaths_suicide   deaths_homicide   deaths_undetermined   deaths_legal_intervention   deaths_terrorism f_* eff_* 
export excel using "counterfactual_policy_effects_18outcomes.xlsx", firstrow(variables) replace
restore




*********************** 2. Policy subtypes ***********************
*********************** 2.1 Legal subcategories (20) ***********************
/*
stock_bg_checks          cumulative stock, legal subcategory: background checks
stock_ccw	             cumulative stock, legal subcategory: carrying a concealed weapon (ccw)
stock_castle	         cumulative stock, legal subcategory: castle doctrine
stock_child_access	     cumulative stock, legal subcategory: child access laws
stock_dealer_lic	     cumulative stock, legal subcategory: dealer license
stock_dv_removal	     cumulative stock, legal subcategory: firearm removal at scene of domestic violence
stock_sales_restr        cumulative stock, legal subcategory: firearm sales restrictions
stock_k12	             cumulative stock, legal subcategory: firearms in K-12 educational settings
stock_college	         cumulative stock, legal subcategory: firearms in college/university
stock_trafficking	     cumulative stock, legal subcategory: gun trafficking
stock_preemption	     cumulative stock, legal subcategory: local laws preempted by state
stock_min_age	         cumulative stock, legal subcategory: minimum age
stock_open_carry	     cumulative stock, legal subcategory: open carry
stock_permit_purch	     cumulative stock, legal subcategory: permit to purchase
stock_prohib_poss	     cumulative stock, legal subcategory: prohibited possessor
stock_registration	     cumulative stock, legal subcategory: registration
stock_lost_stolen_rpt	 cumulative stock, legal subcategory: required reporting of lost or stolen firearms
stock_safety_training	 cumulative stock, legal subcategory: safety training required
stock_untraceable	     cumulative stock, legal subcategory: untraceable firearms
stock_wait_period	     cumulative stock, legal subcategory: waiting period
*/

* Total
reghdfe lndeaths_total stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome,     absorb(state_code year) vce(r)
eststo m1	
* Sex
reghdfe lndeaths_male stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe lndeaths_female stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
esttab m1 m2 m3 using "2.2-total&sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table2.2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Age
*ln_age_0_17 ln_age_18_24 ln_age_25_44 ln_age_45_64 ln_age_65_plus
reghdfe ln_age_0_17 stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1
reghdfe ln_age_18_24 stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_age_25_44 stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_age_45_64 stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_age_65_plus stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
esttab  m1 m2 m3 m4 m5 using "2.3-age.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table2.3-age") stats(N r2_a, labels("Observations" "Adj. R-squared")  fmt(0 3)) nogap

* Race
reghdfe ln_race_white stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_race_black stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_race_aian stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_race_asian_pi stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
esttab  m1 m2 m3 m4 using "2.4-race.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table2.4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Cause of death
reghdfe ln_deaths_unintentional stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_deaths_suicide stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_deaths_homicide stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_deaths_undetermined stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
reghdfe ln_deaths_terrorism stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m6
esttab  m1 m2 m3 m4 m5 m6 using "2.5-death.reason.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap

*********************** 2.2 Firearm types ***********************
/*
stock_hl_handgun	     cumulative stock, firearm type: handgun only
stock_hl_both	         cumulative stock, firearm type: handgun & long gun
stock_hl_longgun	     cumulative stock, firearm type: long gun only
*/

sum stock_hl_handgun stock_hl_both stock_hl_longgun
* Total
reghdfe lndeaths_total stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome,     absorb(state_code year) vce(r)
eststo m1	
* Sex
reghdfe lndeaths_male stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe lndeaths_female stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
esttab m1 m2 m3 using "3.2-total&sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table3.2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Age
*ln_age_0_17 ln_age_18_24 ln_age_25_44 ln_age_45_64 ln_age_65_plus
reghdfe ln_age_0_17  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1
reghdfe ln_age_18_24  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_age_25_44  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_age_45_64  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_age_65_plus  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
esttab  m1 m2 m3 m4 m5 using "3.3-age.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table3.3-age") stats(N r2_a, labels("Observations" "Adj. R-squared")  fmt(0 3)) nogap

* Race
reghdfe ln_race_white  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_race_black  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_race_aian  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_race_asian_pi  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
esttab  m1 m2 m3 m4 using "3.4-race.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table2.4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Cause of death
reghdfe ln_deaths_unintentional  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_deaths_suicide  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_deaths_homicide  stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_deaths_undetermined stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
reghdfe ln_deaths_terrorism stock_hl_handgun stock_hl_both stock_hl_longgun poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m6
esttab  m1 m2 m3 m4 m5 m6 using "3.5-death.reason.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap



*********************** 2.3 Policy attributes ***********************
/*
stock_eff_permissive	 cumulative stock, policy attribute: Permissive
stock_eff_restrictive	 cumulative stock, policy attribute: Restrictive
*/

sum stock_eff_permissive stock_eff_restrictive
* Total
reghdfe lndeaths_total stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome,     absorb(state_code year) vce(r)
eststo m1	
* Sex
reghdfe lndeaths_male stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe lndeaths_female stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
esttab m1 m2 m3 using "3.2-total&sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table3.2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Age
*ln_age_0_17 ln_age_18_24 ln_age_25_44 ln_age_45_64 ln_age_65_plus
reghdfe ln_age_0_17  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1
reghdfe ln_age_18_24  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_age_25_44  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_age_45_64  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_age_65_plus  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
esttab  m1 m2 m3 m4 m5 using "3.3-age.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table3.3-age") stats(N r2_a, labels("Observations" "Adj. R-squared")  fmt(0 3)) nogap

* Race
reghdfe ln_race_white  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_race_black  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_race_aian  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_race_asian_pi  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
esttab  m1 m2 m3 m4 using "3.4-race.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table2.4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Cause of death
reghdfe ln_deaths_unintentional  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_deaths_suicide  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_deaths_homicide  stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_deaths_undetermined stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
reghdfe ln_deaths_terrorism stock_eff_permissive stock_eff_restrictive poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m6
esttab  m1 m2 m3 m4 m5 m6 using "3.5-death.reason.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap







*********************** 3. Synergistic and conflicting effects: policy interactions ***********************
*********************** 3.1 Legal categories and pairwise interactions ***********************
reghdfe lndeaths_total stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period poverty_rate unemp_rate pop_density pct_black lnincome,     absorb(state_code year) vce(r)

sum stock_bg_checks stock_castle stock_ccw stock_child_access stock_college stock_dealer_lic stock_dv_removal stock_k12 stock_lost_stolen_rpt stock_min_age stock_open_carry stock_permit_purch stock_preemption stock_prohib_poss stock_registration stock_safety_training stock_sales_restr stock_trafficking stock_untraceable stock_wait_period

* Category 1: Access Restrictions
* Includes: permit to purchase, background checks, sales restrictions, trafficking, minimum age, prohibited possessor, safety training, waiting period, dealer licence
egen idx_access = rowtotal(stock_permit_purch stock_bg_checks stock_sales_restr stock_trafficking stock_min_age stock_prohib_poss stock_safety_training stock_wait_period stock_dealer_lic), missing

* Category 2: Carry & Storage
* Includes: child access prevention, firearm removal at DV scene, college/university, open carry, concealed carry, castle doctrine, K-12 schools
egen idx_carry = rowtotal(stock_child_access stock_dv_removal stock_college stock_open_carry stock_ccw stock_castle stock_k12), missing

* Category 3: Information & Tracing
* Includes: untraceable firearms, lost/stolen reporting, registration, state preemption
egen idx_trace = rowtotal(stock_untraceable stock_lost_stolen_rpt stock_registration stock_preemption), missing


* 1. Generate centred variables
sum idx_access, meanonly
gen c_acc = idx_access - r(mean)

sum idx_carry, meanonly
gen c_car = idx_carry - r(mean)

sum idx_trace, meanonly
gen c_tra = idx_trace - r(mean)

* 2. Generate pairwise interaction terms
* Access x Carry
gen inter_acc_car = c_acc * c_car

* Access x Tracing
gen inter_acc_tra = c_acc * c_tra

* Carry x Tracing
gen inter_car_tra = c_car * c_tra



local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_acc c_car c_tra inter_acc_car inter_acc_tra inter_car_tra"

* 1. Total and by sex
eststo clear
reghdfe lndeaths_total `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1	
reghdfe lndeaths_male `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe lndeaths_female `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
esttab m1 m2 m3 using "3.2-total&sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) title("Table2.2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap


* 2. Age
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_acc c_car c_tra inter_acc_car inter_acc_tra inter_car_tra"
reghdfe ln_age_0_17 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1
reghdfe ln_age_18_24 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe ln_age_25_44 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
reghdfe ln_age_45_64 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m4	
reghdfe ln_age_65_plus `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m5	
esttab m1 m2 m3 m4 m5 using "3.3-age.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) title("Table3.3-age") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap


* 3. Race
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_acc c_car c_tra inter_acc_car inter_acc_tra inter_car_tra"
reghdfe ln_race_white `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1	
reghdfe ln_race_black `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe ln_race_aian `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
reghdfe ln_race_asian_pi `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m4	
esttab m1 m2 m3 m4 using "3.4-race.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) title("Table3.4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap

* 4. Cause of death
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_acc c_car c_tra inter_acc_car inter_acc_tra inter_car_tra"
reghdfe ln_deaths_unintentional `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1	
reghdfe ln_deaths_suicide `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe ln_deaths_homicide `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
reghdfe ln_deaths_undetermined `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m5	
reghdfe ln_deaths_terrorism `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m6
esttab m1 m2 m3 m4 m5 m6 using "3.5-death.reason.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) title("Table3.5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap



*********************** 2.2 Firearm types ***********************
/*
stock_hl_handgun	     cumulative stock, firearm type: handgun only
stock_hl_both	         cumulative stock, firearm type: handgun & long gun
stock_hl_longgun	     cumulative stock, firearm type: long gun only
*/

sum stock_hl_handgun stock_hl_both stock_hl_longgun
* 1) Centre variables (subtract sample mean)
foreach v of varlist stock_hl_handgun stock_hl_both stock_hl_longgun {
    quietly summarize `v'
    gen `v'_c = `v' - r(mean)
    label var `v'_c "`v' (demeaned)"
}

*--------------------------------------------------
* 2) Pairwise interactions (product of centred variables)
*--------------------------------------------------
gen hg_both_c   = stock_hl_handgun_c * stock_hl_both_c
gen hg_long_c   = stock_hl_handgun_c * stock_hl_longgun_c
gen both_long_c = stock_hl_both_c    * stock_hl_longgun_c

label var hg_both_c   "handgun_c × both_c"
label var hg_long_c   "handgun_c × longgun_c"
label var both_long_c "both_c × longgun_c"


* Total
reghdfe lndeaths_total stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome,     absorb(state_code year) vce(r)
eststo m1	
* Sex
reghdfe lndeaths_male stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe lndeaths_female stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
esttab m1 m2 m3 using "4.2-total&sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table4.2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Age
reghdfe ln_age_0_17  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1
reghdfe ln_age_18_24  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_age_25_44  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_age_45_64  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_age_65_plus  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
esttab  m1 m2 m3 m4 m5 using "4.3-age.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4.3-age") stats(N r2_a, labels("Observations" "Adj. R-squared")  fmt(0 3)) nogap

* Race
reghdfe ln_race_white  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_race_black  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_race_aian  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_race_asian_pi  stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
esttab  m1 m2 m3 m4 using "4.4-race.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4.4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
* Cause of death
reghdfe ln_deaths_unintentional stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m1	
reghdfe ln_deaths_suicide stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m2	
reghdfe ln_deaths_homicide stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m3	
reghdfe ln_deaths_undetermined stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m5	
reghdfe ln_deaths_terrorism stock_hl_handgun_c stock_hl_both_c stock_hl_longgun_c hg_both_c hg_long_c both_long_c poverty_rate unemp_rate pop_density pct_black lnincome, absorb(state_code year)  vce(r)
eststo m6
esttab  m1 m2 m3 m4 m5 m6 using "4.5-death.reason.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4.5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap




*********************** 2.3 Policy attributes ***********************

* Generate centred variables
sum stock_eff_permissive, meanonly
gen c_perm = stock_eff_permissive - r(mean)

sum stock_eff_restrictive, meanonly
gen c_res = stock_eff_restrictive - r(mean)

* Generate interaction term
gen inter_perm_res = c_perm * c_res


local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_perm c_res inter_perm_res"


* Total and by sex
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_perm c_res inter_perm_res"
reghdfe lndeaths_total `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1	
reghdfe lndeaths_male `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe lndeaths_female `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
esttab m1 m2 m3 using "4.2-total&sex.rtf", replace b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  title("Table4.2-sex") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap

* Age
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_perm c_res inter_perm_res"
reghdfe ln_age_0_17 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1
reghdfe ln_age_18_24 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe ln_age_25_44 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
reghdfe ln_age_45_64 `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m4	
reghdfe ln_age_65_plus `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m5	
esttab m1 m2 m3 m4 m5 using "4.3-age.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4.3-age") stats(N r2_a, labels("Observations" "Adj. R-squared")  fmt(0 3)) nogap


* Race
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_perm c_res inter_perm_res"
reghdfe ln_race_white `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1	
reghdfe ln_race_black `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe ln_race_aian `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
reghdfe ln_race_asian_pi `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m4	
esttab m1 m2 m3 m4 using "4.4-race.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4.4-race") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap


* Cause of death
eststo clear
local controls "poverty_rate unemp_rate pop_density pct_black lnincome"
local policy_vars "c_perm c_res inter_perm_res"
reghdfe ln_deaths_unintentional `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m1	
reghdfe ln_deaths_suicide `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m2	
reghdfe ln_deaths_homicide `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m3	
reghdfe ln_deaths_undetermined `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m4	
reghdfe ln_deaths_legal_intervention `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m5	
reghdfe ln_deaths_terrorism `policy_vars' `controls', absorb(state_code year) vce(r)
eststo m6
esttab m1 m2 m3 m4 m5 m6 using "4.5-death.reason.rtf", replace  b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)     title("Table4.5-death.reason") stats(N r2_a, labels("Observations" "Adj. R-squared") fmt(0 3)) nogap
















