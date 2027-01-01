"""Forward the upstream sign-in page between the two device loopbacks."""
import asyncio
import os
import re


DONE = '手机操控已安装并已连接 Pallas'
# The stage while the job finishes after the runner is in (PhoneSetupWatch.trustStage in the app).
TRUST = '组件已装好，等待信任'
INSTALL_STAGES = {'OK Profile verified and runner signed', 'OK Runner installation confirmed',
                  'OK Pallas runner installed and linked'}
# The signer's numbered steps, as the phases Pallas draws its bar from (index.cjs PHASES).
PHASES = {'[4/7]': 'signin', '[5/7]': 'sign', '[6/7]': 'install', '[7/7]': 'link'}
# The anisette server a first sign-in starts on.
ANISETTE = 'https://ani.iloader.app'


def prefer_server(home):
    """The signer tries the server that last worked, then its other ones; a new install starts on
    ANISETTE. Not pinned with --anisette: a pin leaves no way around a server this network blocks."""
    try:
        os.makedirs(home, mode=0o700, exist_ok=True)
        fd = os.open(os.path.join(home, 'anisette-server'), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except OSError:
        return
    with os.fdopen(fd, 'w') as record:
        record.write(ANISETTE)


# `command` replaces the runner arguments (reveal.py signs without a device); `stages` are the
# lines that must all appear, and `success` is the stage the job ends on when they did.
async def run(root, home, ipa, port, config, bridge, relay, command=None, stages=INSTALL_STAGES, success=DONE):
    web = bridge(action='web-relay')['data']
    print('已建立签装页面转发', flush=True)
    async def worker():
        while True:
            try:
                reader, writer = await asyncio.open_connection('10.0.2.2', web['reverse'])
                try:
                    writer.write(web['key'].encode('ascii'))
                    await writer.drain()
                    if await reader.readexactly(1) == b'G':
                        await relay(reader, writer, web['port'])
                finally:
                    writer.close()
            except (OSError, asyncio.IncompleteReadError):
                await asyncio.sleep(.15)

    workers = [asyncio.create_task(worker()) for _ in range(8)]
    env = dict(os.environ, PATH=str(root) + ':' + os.environ['PATH'], PALLAS_WEB_PORT=str(web['port']))
    process = None
    trusted = False
    outcome = '签装中断'
    try:
        argv = command or ['runner', '--web', '--home', str(home), '--ipa', str(ipa), '--port', str(port)]
        prefer_server(str(home))
        process = await asyncio.create_subprocess_exec(str(root/'pallasboot'), *argv,
            env=env, stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        seen = set()
        async for raw in process.stdout:
            line = raw.decode(errors='replace').strip()
            if line[:5] in PHASES:
                bridge(action='phase', value=PHASES[line[:5]])
            if line in stages:
                seen.add(line)
                print(line, flush=True)
                if line == 'OK Runner installation confirmed' and success == DONE and not trusted:
                    # The runner is on the device: its developer can be trusted while the job mounts the
                    # developer image and links it (Pallas puts the trust step on its card from here).
                    bridge(action='stage', value=TRUST)
            elif match := re.fullmatch(r'http://127\.0\.0\.1:(\d+)(/[a-f0-9]{32}/)', line):
                if int(match[1]) != web['port'] or not bridge(action='signer-page', path=match[2])['ok']:
                    raise RuntimeError('无法打开本机签装页面')
                print('已发布本机签装页面', flush=True)
            elif "page is open in Pallas" in line:
                print('已发布本机签装页面', flush=True)
            elif "couldn't serve the page" in line:
                raise RuntimeError('签装器无法监听本机登录页面')
            elif line == 'OK Existing Apple session verified':
                bridge(action='phase', value='sign')
                print('已复用本机 Apple 登录', flush=True)
            elif line == 'OK Signed by a paid team: nothing to trust in Settings' and success == DONE:
                trusted = True
                bridge(action='nothing-to-trust')
            elif 'Apple 7460' in line and not line.startswith('Stopped:'):
                bridge(action='phase', value='certificate')
                print('Apple 开发证书名额已满（Apple 7460），等待在登录页上选择', flush=True)
            elif line.startswith('[4/7]'):
                print('等待在登录页上登录安装用的 Apple 账号', flush=True)
            elif line.startswith('Stopped:'):
                # Detailed upstream messages stay in the on-device page.
                outcome = '签装失败：' + line.removeprefix('Stopped:').strip()[:120]
                print(outcome, flush=True)
        if await process.wait() == 0 and seen == stages:
            outcome = success
            return 0
        return 1
    finally:
        if process and process.returncode is None:
            process.kill()
            await process.wait()
        for task in workers:
            task.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
        bridge(action='end-web', outcome=outcome)
