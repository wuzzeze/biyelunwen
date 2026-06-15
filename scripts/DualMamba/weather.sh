#!/bin/bash

# DualMamba 训练脚本 - Weather 数据集
# 必须：启用 MPS 回退（macOS Apple Silicon）
export PYTORCH_ENABLE_MPS_FALLBACK=1

model_name=DualMamba

# 不同预测长度的实验
# for pred_len in 96 192 336 720
for pred_len in 720
do
    python -u run.py \
      --is_training 1 \
      --root_path ./dataset/ \
      --data_path weather.csv \
      --model_id weather_96_${pred_len} \
      --model $model_name \
      --data custom \
      --features M \
      --seq_len 96 \
      --label_len 48 \
      --pred_len $pred_len \
      --e_layers 1 \
      --d_layers 2 \
      --enc_in 21 \
      --dec_in 21 \
      --c_out 21 \
      --des 'Exp' \
      --d_model 512 \
      --d_ff 512 \
      --d_state1 16 \
      --d_state2 16 \
      --patch_len 16 \
      --stride 8 \
      --batch_size 8 \
      --learning_rate 0.00005 \
      --train_epochs 10 \
      --patience 5 \
      --itr 1 \
      --lradj cosine
done
