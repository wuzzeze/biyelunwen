#!/bin/bash

# FSSM-AD 异常检测脚本 - SWaT 数据集
# SWaT (Secure Water Treatment): 51 维工业控制系统数据
export PYTORCH_ENABLE_MPS_FALLBACK=1

model_name=FSSM_AD

python -u run.py \
  --task_name anomaly_detection \
  --is_training 1 \
  --root_path ./dataset/SWaT \
  --model_id SWaT \
  --model $model_name \
  --data SWAT \
  --features M \
  --seq_len 100 \
  --label_len 0 \
  --pred_len 0 \
  --e_layers 3 \
  --enc_in 51 \
  --dec_in 51 \
  --c_out 51 \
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
