# 缺陷定位完整流程

## 1. 数据准备阶段

### 1.1 文件对构建策略
- **正样本**：真实错误文件（已知的bug相关文件）
- **负样本**：其他源代码文件
- **采样策略**：包含所有源代码文件，保持原始比例

### 1.2 代码版本处理
- **关键点**：必须从对应commit版本中提取代码文件
- **原因**：确保代码特征与bug报告的时间一致性
- **方法**：使用 `git show commit_id:file_path` 命令

## 2. 特征工程阶段

### 2.1 TF-IDF特征
- **目的**：计算bug报告与代码文件的文本相似度
- **方法**：使用sklearn的TfidfVectorizer
- **输出**：余弦相似度分数

### 2.2 文件修改次数特征
- **目的**：利用文件的历史修改频率
- **统计范围**：从项目开始到commit_id为止
- **方法**：使用 `git rev-list --count commit_id -- file_path`

### 2.3 LLM向量特征
- **目的**：获取代码和bug报告的深度语义表示
- **模型**：SentenceTransformer (all-MiniLM-L6-v2)
- **输出**：余弦相似度分数

## 3. 模型训练阶段

### 3.1 分类模型
- **目标**：预测文件是否为错误文件
- **模型**：逻辑回归、随机森林、梯度提升、SVM
- **评估指标**：AUC、精确率、召回率、F1分数

### 3.2 排序模型
- **目标**：为每个bug对文件进行排序
- **方法**：按bug_id分组训练
- **评估指标**：Hit@K、MRR、MAP

## 4. 执行步骤

### 步骤1：构建文件对数据集
```bash
python build_defect_localization_dataset.py
```
- 构建文件对数据集
- 提取代码内容（从对应commit版本）
- 计算TF-IDF相似度

### 步骤2：提取LLM特征
```bash
python extract_llm_features.py
```
- 使用大模型提取向量表示
- 计算LLM相似度
- 进行特征工程

### 步骤3：训练缺陷定位模型
```bash
python train_defect_localization_model.py
```
- 训练分类和排序模型
- 评估Top-K性能
- 分析特征重要性

## 5. 输出文件

### 5.1 数据文件
- `file_pairs_dataset.csv`：文件对数据集
- `file_pairs_with_tfidf.csv`：包含TF-IDF特征
- `file_pairs_with_all_features.csv`：包含所有特征
- `training_dataset.csv`：训练数据集

### 5.2 模型结果
- `classification_results.json`：分类模型结果
- `ranking_results.json`：排序模型结果
- `feature_importance.png`：特征重要性图

## 6. 关键注意事项

### 6.1 数据泄露问题
- 确保只在训练集上训练TF-IDF向量化器
- 使用时间序列分割，避免未来信息泄露

### 6.2 代码版本一致性
- 必须从对应commit版本提取代码
- 不能使用最新版本的代码来预测历史bug

### 6.3 特征标准化
- 对数值特征进行标准化
- 使用对数变换处理修改次数

### 6.4 评估指标
- 分类：AUC、精确率、召回率
- 排序：Hit@K、MRR、MAP
- 重点关注Top-5和Top-10性能

## 7. 预期结果

### 7.1 特征重要性
- LLM相似度通常最重要
- 修改次数提供历史信息
- TF-IDF提供文本匹配信息

### 7.2 性能指标
- 分类AUC > 0.8
- Hit@5 > 0.6
- Hit@10 > 0.8
- MRR > 0.5

## 8. 后续优化方向

### 8.1 特征增强
- 添加代码复杂度特征
- 考虑文件依赖关系
- 引入代码变更模式

### 8.2 模型改进
- 使用深度学习模型
- 集成学习方法
- 多任务学习

### 8.3 数据增强
- 增加更多bug报告
- 考虑不同项目的数据
- 使用数据增强技术

