 There is useful information here. It is mostly valuable for quote filtering and spread sizing, not as standalone directional alpha.                                    
                                                                                                                                                                        
 I stopped creating notebooks. Built a reusable command-line research harness:                                                                                          
                                                                                                                                                                        
 ```text                                                                                                                                                                
   experiments/mm_information.py                                                                                                                                        
   artifacts/mm_information/                                                                                                                                            
 ```                                                                                                                                                                    
                                                                                                                                                                        
 Run with:                                                                                                                                                              
                                                                                                                                                                        
 ```bash                                                                                                                                                                
   python experiments/mm_information.py \                                                                                                                               
     --permutations 499 \                                                                                                                                               
     --output-dir artifacts/mm_information                                                                                                                              
 ```                                                                                                                                                                    
                                                                                                                                                                        
 Experiments completed                                                                                                                                                  
                                                                                                                                                                        
 Data:                                                                                                                                                                  
                                                                                                                                                                        
 - 1,995,205 aggregate trades                                                                                                                                           
 - 69,120 depth observations                                                                                                                                            
 - 5s, 30s, 1m, and 5m panels                                                                                                                                           
 - Two trade days                                                                                                                                                       
 - One overlapping depth day                                                                                                                                            
                                                                                                                                                                        
 Feature families:                                                                                                                                                      
                                                                                                                                                                        
 - Lagged returns: 1/3/12 intervals                                                                                                                                     
 - Realized volatility and range                                                                                                                                        
 - Signed notional flow: 1/3/12 intervals                                                                                                                               
 - Trade-count imbalance                                                                                                                                                
 - Trade intensity and notional shocks                                                                                                                                  
 - Mean trade size                                                                                                                                                      
 - Return × flow interaction                                                                                                                                            
 - Depth imbalance at ±1% through ±5%                                                                                                                                   
 - Inner/outer depth slope                                                                                                                                              
 - Total inner depth                                                                                                                                                    
 - Flow × depth interaction                                                                                                                                             
 - Intraday seasonality                                                                                                                                                 
                                                                                                                                                                        
 Targets:                                                                                                                                                               
                                                                                                                                                                        
 - Future direction                                                                                                                                                     
 - Future absolute return                                                                                                                                               
 - Native horizons of 1, 3, and 12 intervals                                                                                                                            
 - Quote-fill markouts after 1, 3, and 12 intervals                                                                                                                     
                                                                                                                                                                        
 Validation:                                                                                                                                                            
                                                                                                                                                                        
 - Day 1 training → Day 2 testing for trade features                                                                                                                    
 - First-half → second-half testing for the one depth-overlap day                                                                                                       
 - 499 block permutations                                                                                                                                               
 - Blocks enlarged for overlapping targets                                                                                                                              
 - Benjamini–Hochberg multiple-testing correction                                                                                                                       
 - Conditional MI given volatility state                                                                                                                                
 - Within-day rank-IC sign stability                                                                                                                                    
 - Ridge and nonlinear histogram-gradient models                                                                                                                        
 - Quote-side toxicity filtering with fixed maker fees                                                                                                                  
                                                                                                                                                                        
 Total: 576 information tests. Because features and horizons are correlated, the 190 nominal BH discoveries do not represent 190 independent effects.                   
                                                                                                                                                                        
 Useful finding 1: very-short-horizon continuation exists                                                                                                               
                                                                                                                                                                        
 The clearest direction information is at 5 seconds:                                                                                                                    
                                                                                                                                                                        
 ┌───────────────────────┬─────────┬──────────────┬─────────────────────┐                                                                                               
 │ Feature               │ Target  │ Corrected MI │ OOS quintile spread │                                                                                               
 ├───────────────────────┼─────────┼──────────────┼─────────────────────┤                                                                                               
 │ Last 5s return        │ next 5s │ 0.01686 bits │ 0.284 bp            │                                                                                               
 ├───────────────────────┼─────────┼──────────────┼─────────────────────┤                                                                                               
 │ Trade-count imbalance │ next 5s │ 0.00948 bits │ 0.298 bp            │                                                                                               
 ├───────────────────────┼─────────┼──────────────┼─────────────────────┤                                                                                               
 │ Recent 15s return     │ next 5s │ 0.00850 bits │ 0.147 bp            │                                                                                               
 ├───────────────────────┼─────────┼──────────────┼─────────────────────┤                                                                                               
 │ Signed flow           │ next 5s │ 0.00617 bits │ 0.223 bp            │                                                                                               
 ├───────────────────────┼─────────┼──────────────┼─────────────────────┤                                                                                               
 │ 15s signed flow       │ next 5s │ 0.00452 bits │ 0.138 bp            │                                                                                               
 └───────────────────────┴─────────┴──────────────┴─────────────────────┘                                                                                               
                                                                                                                                                                        
 These survive:                                                                                                                                                         
                                                                                                                                                                        
 - Day-to-day testing                                                                                                                                                   
 - Block permutations                                                                                                                                                   
 - BH correction                                                                                                                                                        
 - Same-sign daily rank IC                                                                                                                                              
                                                                                                                                                                        
 Interpretation: immediate returns and aggressive flow continue briefly. For market making, rising price plus buy imbalance primarily means the ask is toxic; the       
 reverse applies to the bid.                                                                                                                                            
                                                                                                                                                                        
 Useful finding 2: volatility is much more predictable than direction                                                                                                   
                                                                                                                                                                        
 Strong future-risk features:                                                                                                                                           
                                                                                                                                                                        
 ┌─────────────────┬──────────────────────────┬──────────────┬──────────────────────┐                                                                                   
 │ Feature         │ Target                   │ Corrected MI │ OOS magnitude spread │                                                                                   
 ├─────────────────┼──────────────────────────┼──────────────┼──────────────────────┤                                                                                   
 │ Lagged RV       │ next 5s absolute return  │ 0.05444 bits │ 0.716 bp             │                                                                                   
 ├─────────────────┼──────────────────────────┼──────────────┼──────────────────────┤                                                                                   
 │ Current range   │ next 5s absolute return  │ 0.04383 bits │ 0.494 bp             │                                                                                   
 ├─────────────────┼──────────────────────────┼──────────────┼──────────────────────┤                                                                                   
 │ Lagged RV       │ next 90s absolute return │ 0.03287 bits │ 2.378 bp             │                                                                                   
 ├─────────────────┼──────────────────────────┼──────────────┼──────────────────────┤                                                                                   
 │ Lagged RV       │ next 15s absolute return │ 0.03095 bits │ 1.152 bp             │                                                                                   
 ├─────────────────┼──────────────────────────┼──────────────┼──────────────────────┤                                                                                   
 │ Trade intensity │ next 5s absolute return  │ 0.02437 bits │ 0.332 bp             │                                                                                   
 ├─────────────────┼──────────────────────────┼──────────────┼──────────────────────┤                                                                                   
 │ 1m range        │ next 3m absolute return  │ 0.02372 bits │ 2.374 bp             │                                                                                   
 └─────────────────┴──────────────────────────┴──────────────┴──────────────────────┘                                                                                   
                                                                                                                                                                        
 This is directly relevant to:                                                                                                                                          
                                                                                                                                                                        
 - Quote-width selection                                                                                                                                                
 - Order-size reduction                                                                                                                                                 
 - Cancellation urgency                                                                                                                                                 
 - Inventory caps                                                                                                                                                       
 - Temporarily disabling market making                                                                                                                                  
                                                                                                                                                                        
 The strongest reusable state is therefore not “which way?” but “how dangerous is the next interval?”                                                                   
                                                                                                                                                                        
 Useful finding 3: depth may contain slower information                                                                                                                 
                                                                                                                                                                        
 On the single overlapping depth day:                                                                                                                                   
                                                                                                                                                                        
 - ±2% and ±3% imbalance contains information about 12-minute direction.                                                                                                
 - Depth slope and total inner depth contain information about future absolute returns.                                                                                 
 - A depth-only 1m ridge model produced:                                                                                                                                
   - OOS correlation: 0.0783                                                                                                                                            
   - R²: 0.00305                                                                                                                                                        
   - Gross break-even cost: 0.477 bp                                                                                                                                    
                                                                                                                                                                        
 However, this is only first-half → second-half validation on one day. It is promising enough to collect more data, but not validated enough to use.                    
                                                                                                                                                                        
 Adding depth to 5s price/flow models made only a tiny difference:                                                                                                      
                                                                                                                                                                        
 - Ridge correlation: 0.0736 → 0.0758                                                                                                                                   
 - R²: 0.00504 → 0.00338                                                                                                                                                
                                                                                                                                                                        
 So current evidence favors depth as a slower risk/regime feature, not a 5-second directional feature.                                                                  
                                                                                                                                                                        
 Model result                                                                                                                                                           
                                                                                                                                                                        
 Best chronological Day 1 → Day 2 model:                                                                                                                                
                                                                                                                                                                        
 - 5s histogram gradient model                                                                                                                                          
 - Price features only                                                                                                                                                  
 - Correlation: 0.0870                                                                                                                                                  
 - Direction AUC: 0.5682                                                                                                                                                
 - R²: 0.00567                                                                                                                                                          
 - Gross break-even one-way cost: 0.117 bp                                                                                                                              
                                                                                                                                                                        
 Adding flow:                                                                                                                                                           
                                                                                                                                                                        
 - AUC improved to 0.5725                                                                                                                                               
 - Correlation remained 0.0867                                                                                                                                          
 - Break-even cost: 0.121 bp                                                                                                                                            
                                                                                                                                                                        
 This is statistically real in the sample but too small for standalone crossing or frequent directional trading.                                                        
                                                                                                                                                                        
 Most relevant MM experiment: quote-side filtering                                                                                                                      
                                                                                                                                                                        
 A ridge score trained on Day 1 was used to suppress the predicted toxic quote side on Day 2.                                                                           
                                                                                                                                                                        
 Predetermined configuration:                                                                                                                                           
                                                                                                                                                                        
 - 5 bp half-spread                                                                                                                                                     
 - 2 bp maker fee                                                                                                                                                       
 - 50% confidence gate                                                                                                                                                  
 - Three-interval markout                                                                                                                                               
                                                                                                                                                                        
 ┌───────────┬────────────────────┬──────────────────────┬────────────────────────┐                                                                                     
 │ Timeframe │ Fill participation │ Baseline improvement │ Resulting mean markout │                                                                                     
 ├───────────┼────────────────────┼──────────────────────┼────────────────────────┤                                                                                     
 │ 5s        │ 77.3%              │ +0.214 bp            │ −2.483 bp              │                                                                                     
 ├───────────┼────────────────────┼──────────────────────┼────────────────────────┤                                                                                     
 │ 30s       │ 71.0%              │ +0.387 bp            │ −2.116 bp              │                                                                                     
 ├───────────┼────────────────────┼──────────────────────┼────────────────────────┤                                                                                     
 │ 1m        │ 67.9%              │ +0.320 bp            │ −1.714 bp              │                                                                                     
 ├───────────┼────────────────────┼──────────────────────┼────────────────────────┤                                                                                     
 │ 5m        │ 71.0%              │ −0.226 bp            │ −1.653 bp              │                                                                                     
 └───────────┴────────────────────┴──────────────────────┴────────────────────────┘                                                                                     
                                                                                                                                                                        
 This is the main practical result:                                                                                                                                     
                                                                                                                                                                        
 ▏ The information score identifies some toxic fills, but 5 bp quotes remain negative after fees and adverse selection.                                                 
                                                                                                                                                                        
 Wider 8–12 bp quotes sometimes produce positive markouts, but fills become sparse and the best settings were selected from the same short sample. They are hypotheses, 
 not optimal parameters.                                                                                                                                                
                                                                                                                                                                        
 Dead ends                                                                                                                                                              
                                                                                                                                                                        
 - Standalone high-frequency directional trading: edge is below realistic costs.                                                                                        
 - HAR as an intraday MM spread input: too slow; little additional value at 5s/30s.                                                                                     
 - Adding every feature to nonlinear models: no improvement over simpler price state.                                                                                   
 - 5-minute touch-fill profitability: mostly an intrabar fill-model artifact.                                                                                           
 - Raw depth imbalance at 5s: little incremental model value.                                                                                                           
 - Long-horizon 5m effects weakened sharply once permutation blocks respected overlapping targets.                                                                      
                                                                                                                                                                        
 Artifacts                                                                                                                                                              
                                                                                                                                                                        
 Generated:                                                                                                                                                             
                                                                                                                                                                        
 ```text                                                                                                                                                                
   artifacts/mm_information/information_scan.csv                                                                                                                        
   artifacts/mm_information/daily_feature_stability.csv                                                                                                                 
   artifacts/mm_information/stability_summary.csv                                                                                                                       
   artifacts/mm_information/model_scan.csv                                                                                                                              
   artifacts/mm_information/quote_filter_scan.csv                                                                                                                       
   artifacts/mm_information/summary.json                                                                                                                                
                                                                                                                                                                        
   artifacts/mm_information/information_heatmap.png                                                                                                                     
   artifacts/mm_information/top_information_candidates.png                                                                                                              
   artifacts/mm_information/stable_daily_rank_ic.png                                                                                                                    
   artifacts/mm_information/oos_model_relevance.png                                                                                                                     
   artifacts/mm_information/quote_filter_improvement.png                                                                                                                
 ```                                                                                                                                                                    
                                                                                                                                                                        
 No C++ extension was justified yet: the complete 1.995M-trade, 576-test, 499-permutation run finishes in roughly 2.5 minutes. The binding constraint is now data       
 breadth and missing BBO/queue state, not compute.         