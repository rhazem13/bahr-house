from lib import *
S={'1':('9c5c42','clay'),'2':('41656b','sea')}; W={'1':('cfa882','sand'),'2':('9fa88c','sage')}; K={'1':('8a9a86','sage'),'2':('2f4b57','ink')}
def apply_variant(L,swap):
    k,i=L[3],L[-1]
    if k=='S': swap((5,),fabric('sofaV',S[i][0],5,scale=430,slub=.09))
    if k=='W': swap((4,),plaster('plasterV',W[i][0],4,amp=1.3))
    if k=='K': swap((6,),simple('paintV',K[i][0],.5,id=6,var=.04))
