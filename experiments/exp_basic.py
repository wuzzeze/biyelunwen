import os
import torch
from model import Transformer, Informer, Reformer, Flowformer, Flashformer, \
    iTransformer, iInformer, iReformer, iFlowformer, iFlashformer, SAMBA, CARD, PatchTST, GPT4TS, \
    DLinear, DualMamba, AdaNSMamba, FSSM_AD

class Exp_Basic(object):
    def __init__(self, args):
        self.args = args
        self.model_dict = {
            'Transformer': Transformer,
            'Informer': Informer,
            'Reformer': Reformer,
            'Flowformer': Flowformer,
            'Flashformer': Flashformer,
            'iTransformer': iTransformer,
            'iInformer': iInformer,
            'iReformer': iReformer,
            'iFlowformer': iFlowformer,
            'iFlashformer': iFlashformer,
            'SAMBA': SAMBA,
            'PatchTST': PatchTST,
            'CARD': CARD,
            'GPT4TS': GPT4TS,
            'DLinear': DLinear,
            'DualMamba': DualMamba,
            'AdaNSMamba': AdaNSMamba,
            'FSSM_AD': FSSM_AD,
        }
        self.device = self._acquire_device()
        self.model = self._build_model().to(self.device)

    def _build_model(self):
        raise NotImplementedError
        return None

    def _acquire_device(self):
        """
        获取计算设备，支持 CUDA、MPS (Apple Silicon) 和 CPU
        优先级：CUDA > MPS > CPU
        """
        if self.args.use_gpu:
            if torch.cuda.is_available():
                # NVIDIA GPU (CUDA)
                os.environ["CUDA_VISIBLE_DEVICES"] = str(
                    self.args.gpu) if not self.args.use_multi_gpu else self.args.devices
                device = torch.device('cuda:{}'.format(self.args.gpu))
                print('Use GPU: cuda:{}'.format(self.args.gpu))
            elif torch.backends.mps.is_available():
                # Apple Silicon GPU (MPS)
                device = torch.device('mps')
                print('Use Apple Silicon MPS acceleration')
            else:
                device = torch.device('cpu')
                print('GPU not available, use CPU')
        else:
            device = torch.device('cpu')
            print('Use CPU')
        return device

    def _get_data(self):
        pass

    def vali(self):
        pass

    def train(self):
        pass

    def test(self):
        pass
