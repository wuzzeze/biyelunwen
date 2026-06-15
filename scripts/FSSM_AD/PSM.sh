#!/bin/bash

# FSSM-AD 异常检测脚本 - PSM 数据集
# PSM (Pooled Server Metrics): 25 维服务器指标数据
export PYTORCH_ENABLE_MPS_FALLBACK=1

model_name=FSSM_AD

python -u run.py \
  --task_name anomaly_detection \
  --is_training 1 \
  --root_path ./dataset/PSM \
  --model_id PSM \
  --model $model_name \
  --data PSM \
  --features M \
  --seq_len 100 \
  --label_len 0 \
  --pred_len 0 \
  --e_layers 3 \
  --enc_in 25 \
  --dec_in 25 \
  --c_out 25 \
  --d_model 128 \
  --d_ff 256 \
  --d_state1 16 \
  --d_state2 16 \
  --patch_len 8 \
  --stride 8 \
  --batch_size 128 \
  --learning_rate 0.0001 \
  --train_epochs 10 \
  --patience 3 \
  --anomaly_ratio 1.0 \
  --des 'Exp' \
  --itr 1
