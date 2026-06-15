#!/bin/bash

# FSSM-AD 异常检测脚本 - SMD 数据集
# SMD (Server Machine Dataset): 38 维服务器监控数据
export PYTORCH_ENABLE_MPS_FALLBACK=1

model_name=FSSM_AD

python -u run.py \
  --task_name anomaly_detection \
  --is_training 1 \
  --root_path ./dataset/SMD \
  --model_id SMD \
  --model $model_name \
  --data SMD \
  --features M \
  --seq_len 100 \
  --label_len 0 \
  --pred_len 0 \
  --e_layers 3 \
  --enc_in 38 \
  --dec_in 38 \
  --c_out 38 \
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
  --anomaly_ratio 0.5 \
  --des 'Exp' \
  --itr 1
