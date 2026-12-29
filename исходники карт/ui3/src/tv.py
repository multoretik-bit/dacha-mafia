import re,sys
src=open("tt4.py",encoding="utf8").read(); i=src.index('    pg.click("[data-trgo]")')
j=src.index('build(", TRE'); k=src.index("\n",j)
head=src[:j]+src[k:i].replace("hubTree').scrollIntoView({ block: 'center' })","hubTree').scrollIntoView({ block: 'center' })")
T="'"+(sys.argv[6] if len(sys.argv)>6 else "a")+"'"
exec(head.replace('"tile")',f'"tile"+{T})')+f'''    pg.click("[data-trgo]"); pg.wait_for_timeout(1200); snap(pg,"tree"+{T})
    print(W,H,pg.evaluate("()=>{{const m=document.getElementById('trScene').getScreenCTM(),y=new DOMPoint(200,18).matrixTransform(m).y;return [Math.round(document.getElementById('trStage').getBoundingClientRect().top),Math.round(y)]}}"),errs); b.close()
''')
