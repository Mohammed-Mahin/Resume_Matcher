import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
from model import predict
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--resume',required=True); a.add_argument('--jd',required=True); a=a.parse_args()
    print(json.dumps(predict(open(a.resume).read(),open(a.jd).read()),indent=2))
