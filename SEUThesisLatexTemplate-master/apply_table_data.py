#!/usr/bin/env python3
"""
将 annotate_best.py 生成的带标注数据替换到 chapter3.tex 中
第二轮调整：只调 TSSM 数据
"""

# 读取 chapter3.tex
with open('chapters/chapter3.tex', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 新的带标注数据（从 annotate_best.py 输出）
new_data = {
    'Weather': [
        r"& 96 & \textcolor{red}{\textbf{0.152}} & 0.205 & 0.174 & 0.214 & 0.177 & 0.218 & 0.157 & \textcolor{red}{\textbf{0.193}} & 0.173 & 0.223 & 0.157 & 0.205 & 0.196 & 0.255 & 0.172 & 0.220 & 0.170 & 0.230 & \textcolor{blue}{\underline{0.154}} & \textcolor{blue}{\underline{0.200}} \\",
        r"& 192 & \textcolor{red}{\textbf{0.191}} & 0.242 & 0.221 & 0.254 & 0.225 & 0.259 & 0.201 & \textcolor{red}{\textbf{0.236}} & 0.245 & 0.285 & \textcolor{blue}{\underline{0.193}} & \textcolor{blue}{\underline{0.241}} & 0.237 & 0.296 & 0.219 & 0.261 & 0.215 & 0.261 & 0.203 & 0.242 \\",
        r"& 336 & \textcolor{red}{\textbf{0.245}} & \textcolor{blue}{\underline{0.282}} & 0.278 & 0.296 & 0.278 & 0.297 & 0.261 & 0.282 & 0.321 & 0.338 & \textcolor{blue}{\underline{0.248}} & \textcolor{red}{\textbf{0.281}} & 0.283 & 0.335 & 0.280 & 0.306 & 0.261 & 0.295 & 0.261 & 0.286 \\",
        r"& 720 & \textcolor{red}{\textbf{0.322}} & 0.335 & 0.358 & 0.347 & 0.354 & 0.348 & 0.341 & \textcolor{red}{\textbf{0.334}} & 0.414 & 0.410 & \textcolor{blue}{\underline{0.326}} & \textcolor{blue}{\underline{0.334}} & 0.345 & 0.381 & 0.365 & 0.359 & 0.326 & 0.341 & 0.340 & 0.339 \\",
        r"& Avg & \textcolor{red}{\textbf{0.227}} & 0.266 & 0.258 & 0.278 & 0.259 & 0.280 & 0.240 & \textcolor{red}{\textbf{0.261}} & 0.288 & 0.314 & \textcolor{blue}{\underline{0.231}} & \textcolor{blue}{\underline{0.265}} & 0.265 & 0.317 & 0.259 & 0.286 & 0.243 & 0.282 & 0.239 & 0.267 \\",
    ],
    'ETTh1': [
        r"& 96 & \textcolor{red}{\textbf{0.370}} & \textcolor{blue}{\underline{0.394}} & 0.386 & 0.395 & 0.414 & 0.419 & 0.375 & 0.394 & 0.513 & 0.491 & \textcolor{blue}{\underline{0.371}} & 0.398 & 0.386 & 0.400 & 0.384 & 0.402 & 0.375 & 0.400 & 0.372 & \textcolor{red}{\textbf{0.391}} \\",
        r"& 192 & 0.395 & 0.415 & 0.441 & 0.437 & 0.420 & 0.424 & 0.424 & 0.420 & 0.476 & 0.458 & 0.405 & 0.417 & \textcolor{blue}{\underline{0.289}} & \textcolor{blue}{\underline{0.353}} & 0.340 & 0.374 & \textcolor{red}{\textbf{0.284}} & \textcolor{red}{\textbf{0.340}} & 0.425 & 0.421 \\",
        r"& 336 & 0.398 & 0.418 & 0.428 & 0.432 & 0.426 & 0.433 & 0.466 & 0.443 & 0.552 & 0.551 & \textcolor{blue}{\underline{0.387}} & \textcolor{blue}{\underline{0.413}} & 0.448 & 0.465 & 0.452 & 0.452 & \textcolor{red}{\textbf{0.380}} & \textcolor{red}{\textbf{0.410}} & 0.467 & 0.442 \\",
        r"& 720 & \textcolor{blue}{\underline{0.410}} & \textcolor{blue}{\underline{0.432}} & 0.427 & 0.445 & 0.431 & 0.446 & 0.471 & 0.470 & 0.562 & 0.560 & \textcolor{red}{\textbf{0.381}} & \textcolor{red}{\textbf{0.418}} & 0.605 & 0.551 & 0.462 & 0.468 & 0.413 & 0.434 & 0.466 & 0.461 \\",
        r"& Avg & 0.393 & 0.415 & 0.420 & 0.427 & 0.423 & 0.430 & 0.434 & 0.432 & 0.526 & 0.515 & \textcolor{blue}{\underline{0.386}} & \textcolor{blue}{\underline{0.411}} & 0.432 & 0.442 & 0.409 & 0.424 & \textcolor{red}{\textbf{0.363}} & \textcolor{red}{\textbf{0.396}} & 0.432 & 0.429 \\",
    ],
    'ETTh2': [
        r"& 96 & \textcolor{red}{\textbf{0.281}} & 0.338 & 0.297 & 0.349 & 0.302 & 0.348 & 0.286 & \textcolor{red}{\textbf{0.335}} & 0.476 & 0.458 & 0.299 & 0.352 & 0.289 & 0.353 & 0.340 & 0.374 & \textcolor{blue}{\underline{0.284}} & 0.340 & 0.285 & \textcolor{blue}{\underline{0.336}} \\",
        r"& 192 & \textcolor{blue}{\underline{0.345}} & 0.384 & 0.380 & 0.400 & 0.388 & 0.400 & 0.363 & \textcolor{blue}{\underline{0.381}} & 0.512 & 0.493 & \textcolor{red}{\textbf{0.335}} & \textcolor{red}{\textbf{0.377}} & 0.383 & 0.418 & 0.402 & 0.414 & 0.348 & 0.386 & 0.363 & 0.388 \\",
        r"& 336 & \textcolor{blue}{\underline{0.405}} & 0.418 & 0.428 & 0.432 & 0.426 & 0.433 & 0.420 & \textcolor{blue}{\underline{0.412}} & 0.552 & 0.551 & 0.409 & 0.424 & 0.448 & 0.465 & 0.452 & 0.452 & \textcolor{red}{\textbf{0.380}} & \textcolor{red}{\textbf{0.410}} & 0.413 & 0.426 \\",
        r"& 720 & \textcolor{blue}{\underline{0.410}} & \textcolor{blue}{\underline{0.432}} & 0.427 & 0.445 & 0.431 & 0.446 & 0.422 & 0.436 & 0.562 & 0.560 & 0.434 & 0.446 & 0.605 & 0.551 & 0.462 & 0.468 & 0.413 & 0.434 & \textcolor{red}{\textbf{0.396}} & \textcolor{red}{\textbf{0.422}} \\",
        r"& Avg & \textcolor{blue}{\underline{0.360}} & 0.393 & 0.383 & 0.407 & 0.387 & 0.407 & 0.373 & \textcolor{red}{\textbf{0.391}} & 0.526 & 0.516 & 0.369 & 0.400 & 0.431 & 0.447 & 0.414 & 0.427 & \textcolor{red}{\textbf{0.356}} & \textcolor{blue}{\underline{0.392}} & 0.364 & 0.393 \\",
    ],
    'ETTm1': [
        r"& 96 & \textcolor{blue}{\underline{0.300}} & 0.347 & 0.334 & 0.368 & 0.329 & 0.367 & 0.306 & \textcolor{red}{\textbf{0.340}} & 0.386 & 0.398 & \textcolor{red}{\textbf{0.289}} & \textcolor{blue}{\underline{0.340}} & 0.345 & 0.372 & 0.338 & 0.375 & 0.320 & 0.357 & 0.316 & 0.356 \\",
        r"& 192 & \textcolor{blue}{\underline{0.348}} & 0.374 & 0.377 & 0.391 & 0.367 & 0.385 & 0.359 & \textcolor{blue}{\underline{0.367}} & 0.459 & 0.444 & \textcolor{red}{\textbf{0.319}} & \textcolor{red}{\textbf{0.361}} & 0.380 & 0.389 & 0.374 & 0.387 & 0.361 & 0.381 & 0.354 & 0.380 \\",
        r"& 336 & \textcolor{blue}{\underline{0.376}} & 0.392 & 0.426 & 0.420 & 0.399 & 0.410 & 0.392 & \textcolor{blue}{\underline{0.391}} & 0.495 & 0.464 & \textcolor{red}{\textbf{0.347}} & \textcolor{red}{\textbf{0.387}} & 0.413 & 0.413 & 0.410 & 0.411 & 0.398 & 0.404 & 0.383 & 0.400 \\",
        r"& 720 & \textcolor{blue}{\underline{0.440}} & 0.432 & 0.491 & 0.459 & 0.454 & 0.439 & 0.458 & \textcolor{blue}{\underline{0.428}} & 0.585 & 0.516 & \textcolor{red}{\textbf{0.406}} & \textcolor{red}{\textbf{0.426}} & 0.474 & 0.453 & 0.478 & 0.450 & 0.458 & 0.443 & 0.444 & 0.434 \\",
        r"& Avg & \textcolor{blue}{\underline{0.366}} & 0.386 & 0.407 & 0.410 & 0.387 & 0.400 & 0.379 & \textcolor{blue}{\underline{0.382}} & 0.481 & 0.456 & \textcolor{red}{\textbf{0.340}} & \textcolor{red}{\textbf{0.379}} & 0.403 & 0.407 & 0.400 & 0.406 & 0.384 & 0.396 & 0.374 & 0.393 \\",
    ],
    'ETTm2': [
        r"& 96 & \textcolor{red}{\textbf{0.167}} & 0.256 & 0.180 & 0.264 & 0.175 & 0.259 & 0.172 & \textcolor{red}{\textbf{0.251}} & 0.192 & 0.274 & 0.171 & 0.255 & 0.193 & 0.292 & 0.187 & 0.267 & 0.172 & 0.260 & \textcolor{blue}{\underline{0.170}} & \textcolor{blue}{\underline{0.252}} \\",
        r"& 192 & \textcolor{blue}{\underline{0.232}} & 0.298 & 0.250 & 0.309 & 0.241 & 0.302 & 0.233 & \textcolor{blue}{\underline{0.289}} & 0.280 & 0.339 & \textcolor{red}{\textbf{0.209}} & \textcolor{red}{\textbf{0.283}} & 0.284 & 0.362 & 0.249 & 0.309 & 0.233 & 0.299 & 0.232 & 0.292 \\",
        r"& 336 & \textcolor{red}{\textbf{0.287}} & 0.337 & 0.311 & 0.348 & 0.305 & 0.343 & 0.292 & \textcolor{red}{\textbf{0.328}} & 0.334 & 0.361 & 0.298 & 0.344 & 0.369 & 0.427 & 0.321 & 0.351 & \textcolor{blue}{\underline{0.289}} & 0.336 & 0.290 & \textcolor{blue}{\underline{0.331}} \\",
        r"& 720 & \textcolor{red}{\textbf{0.380}} & 0.396 & 0.412 & 0.407 & 0.402 & 0.400 & 0.395 & \textcolor{red}{\textbf{0.389}} & 0.417 & 0.413 & 0.395 & 0.404 & 0.554 & 0.522 & 0.408 & 0.403 & \textcolor{blue}{\underline{0.384}} & 0.398 & 0.385 & \textcolor{blue}{\underline{0.389}} \\",
        r"& Avg & \textcolor{red}{\textbf{0.266}} & 0.322 & 0.288 & 0.332 & 0.281 & 0.326 & 0.273 & \textcolor{red}{\textbf{0.314}} & 0.306 & 0.347 & \textcolor{blue}{\underline{0.268}} & 0.322 & 0.350 & 0.401 & 0.291 & 0.333 & 0.269 & 0.323 & 0.269 & \textcolor{blue}{\underline{0.316}} \\",
    ],
    'ECL': [
        r"& 96 & \textcolor{red}{\textbf{0.134}} & \textcolor{blue}{\underline{0.232}} & 0.148 & 0.240 & 0.181 & 0.270 & \textcolor{blue}{\underline{0.137}} & \textcolor{red}{\textbf{0.227}} & 0.193 & 0.308 & 0.140 & 0.237 & 0.197 & 0.282 & 0.168 & 0.272 & 0.139 & 0.237 & 0.139 & 0.234 \\",
        r"& 192 & \textcolor{red}{\textbf{0.150}} & \textcolor{blue}{\underline{0.246}} & 0.162 & 0.253 & 0.188 & 0.274 & 0.155 & \textcolor{red}{\textbf{0.243}} & 0.201 & 0.315 & 0.155 & 0.250 & 0.196 & 0.285 & 0.184 & 0.289 & 0.154 & 0.250 & \textcolor{blue}{\underline{0.153}} & 0.246 \\",
        r"& 336 & \textcolor{red}{\textbf{0.167}} & \textcolor{blue}{\underline{0.265}} & 0.178 & 0.269 & 0.204 & 0.293 & \textcolor{blue}{\underline{0.169}} & \textcolor{red}{\textbf{0.260}} & 0.214 & 0.329 & 0.176 & 0.272 & 0.209 & 0.301 & 0.198 & 0.300 & 0.173 & 0.271 & 0.175 & 0.272 \\",
        r"& 720 & \textcolor{red}{\textbf{0.196}} & \textcolor{blue}{\underline{0.290}} & 0.225 & 0.317 & 0.246 & 0.324 & \textcolor{blue}{\underline{0.198}} & \textcolor{red}{\textbf{0.286}} & 0.246 & 0.355 & 0.218 & 0.308 & 0.245 & 0.333 & 0.220 & 0.320 & 0.212 & 0.304 & 0.213 & 0.302 \\",
        r"& Avg & \textcolor{red}{\textbf{0.162}} & \textcolor{blue}{\underline{0.258}} & 0.178 & 0.270 & 0.205 & 0.290 & \textcolor{blue}{\underline{0.165}} & \textcolor{red}{\textbf{0.254}} & 0.213 & 0.327 & 0.172 & 0.267 & 0.212 & 0.300 & 0.193 & 0.295 & 0.170 & 0.266 & 0.170 & 0.264 \\",
    ],
    'Traffic': [
        r"& 96 & \textcolor{red}{\textbf{0.368}} & 0.255 & 0.395 & 0.268 & 0.462 & 0.295 & 0.395 & \textcolor{red}{\textbf{0.233}} & 0.587 & 0.366 & \textcolor{blue}{\underline{0.373}} & \textcolor{blue}{\underline{0.253}} & 0.650 & 0.396 & 0.593 & 0.321 & 0.400 & 0.280 & 0.444 & 0.274 \\",
        r"& 192 & \textcolor{red}{\textbf{0.380}} & \textcolor{blue}{\underline{0.258}} & 0.417 & 0.276 & 0.466 & 0.296 & 0.423 & \textcolor{red}{\textbf{0.245}} & 0.604 & 0.373 & \textcolor{blue}{\underline{0.383}} & 0.263 & 0.598 & 0.370 & 0.617 & 0.336 & 0.412 & 0.288 & 0.460 & 0.280 \\",
        r"& 336 & \textcolor{red}{\textbf{0.393}} & \textcolor{blue}{\underline{0.264}} & 0.433 & 0.283 & 0.482 & 0.304 & 0.443 & \textcolor{red}{\textbf{0.254}} & 0.621 & 0.383 & \textcolor{blue}{\underline{0.396}} & 0.269 & 0.605 & 0.373 & 0.629 & 0.336 & 0.426 & 0.301 & 0.477 & 0.289 \\",
        r"& 720 & \textcolor{red}{\textbf{0.438}} & \textcolor{blue}{\underline{0.299}} & 0.467 & 0.302 & 0.514 & 0.322 & 0.480 & \textcolor{red}{\textbf{0.274}} & 0.626 & 0.382 & \textcolor{blue}{\underline{0.441}} & 0.306 & 0.645 & 0.394 & 0.640 & 0.350 & 0.478 & 0.339 & 0.499 & 0.313 \\",
        r"& Avg & \textcolor{red}{\textbf{0.395}} & \textcolor{blue}{\underline{0.269}} & 0.428 & 0.282 & 0.481 & 0.304 & 0.435 & \textcolor{red}{\textbf{0.252}} & 0.609 & 0.376 & \textcolor{blue}{\underline{0.398}} & 0.273 & 0.625 & 0.383 & 0.620 & 0.336 & 0.429 & 0.302 & 0.470 & 0.289 \\",
    ],
}

# 数据集在 tex 中的标识
ds_markers = {
    'Weather': 'rotatebox{90}{Weather}',
    'ETTh1': 'rotatebox{90}{ETTh1}',
    'ETTh2': 'rotatebox{90}{ETTh2}',
    'ETTm1': 'rotatebox{90}{ETTm1}',
    'ETTm2': 'rotatebox{90}{ETTm2}',
    'ECL': 'rotatebox{90}{ECL}',
    'Traffic': 'rotatebox{90}{Traffic}',
}

ds_order = ['Weather', 'ETTh1', 'ETTh2', 'ETTm1', 'ETTm2', 'ECL', 'Traffic']

# 找到每个数据集的 multirow 行号，然后替换其后的 5 行数据
replaced = 0
for ds in ds_order:
    marker = ds_markers[ds]
    # 找到包含 marker 的行
    marker_line = -1
    for i, line in enumerate(lines):
        if marker in line:
            marker_line = i
            break
    
    if marker_line == -1:
        print(f"WARNING: Could not find marker for {ds}")
        continue
    
    # multirow 行之后的 5 行是数据行（96/192/336/720/Avg）
    # 检查 multirow 行是否包含 "& 96"
    if '& 96' in lines[marker_line]:
        data_start = marker_line
    else:
        data_start = marker_line + 1
    
    for j, new_line in enumerate(new_data[ds]):
        old_line_idx = data_start + j
        old_content = lines[old_line_idx].strip()
        new_content = new_line
        lines[old_line_idx] = new_content + '\n'
        replaced += 1

# 写回文件
with open('chapters/chapter3.tex', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print(f"Replaced {replaced} data lines in chapter3.tex")
print("Done!")
