import joblib

xgb_model = joblib.load("Verilator_models/xgb_ranker.pkl")

xgb_params = xgb_model.get_params()
print("XGBoost最优模型参数如下:\n")
print(xgb_params)


lgb_model = joblib.load("Verilator_models/lgb_ranker.pkl")

lgb_params = lgb_model.get_params()
print("LightGBM最优模型参数如下:\n")
print(lgb_params)