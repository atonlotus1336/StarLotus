"""Independent functional checks for a frozen Click source tree. Only standard Python plus Click."""
import os,sys,json
sys.path.insert(0,sys.argv[1])
import click
def check(nargs,argv,env=None,default=None,required=False,kind=str):
    os.environ.pop('ITEMS',None)
    if env is not None:os.environ['ITEMS']=env
    arg=click.Argument(['items'],nargs=nargs,envvar='ITEMS',required=required,type=kind,default=default)
    cmd=click.Command('test',params=[arg],callback=lambda items:items)
    try:return cmd.main(args=argv,prog_name='x',standalone_mode=False)
    except click.UsageError:return 'usage'
def run():
    return dict(variadic=check(-1,[],'red blue')==('red','blue'),
                short=check(2,[],'red')=='usage',
                long=check(2,[],'red blue green')=='usage',
                default=check(2,[],default=('only',))=='usage',
                csv=check(-1,[],'csv:red,blue')==('red','blue'),
                bounded=check(2,[],'csv:red,blue')==('red','blue'),
                csv_scalar=check(1,[],'csv:red,blue')=='csv:red,blue',
                explicit=check(-1,['yes','two'],'red blue')==('yes','two'),
                cli=check(2,['yes','two'],'blue')==('yes','two'),
                valid=check(2,[],'red blue')==('red','blue'),
                missing=check(2,[],required=True)=='usage',
                scalar=check(1,[],'red blue')=='red blue',
                typed=check(2,[],'1 2',kind=int)==(1,2),
                bad=check(2,[],'a b',kind=int)=='usage',
                empty=check(-1,[])==())
print(json.dumps(run()))
