import nonebot
from nonebot import require
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, Message, MessageSegment
from nonebot.permission import SuperUser
from nonebot.plugin.on import on_message
from nonebot.rule import fullmatch

__driver = nonebot.get_driver()

__listens: dict[str, list[int]]


def __load_listens():
    global __listens
    __listens = {}
    try:
        __listens = getattr(__driver.config, 'bilidy')['listen_groups']
    except AttributeError:
        pass


__load_listens()


@on_message(rule=fullmatch(('动态',)), permission=SuperUser()).handle()
async def _(bot: Bot, event: GroupMessageEvent):
    from .dynamic import select_broadcast_dynamics, get_dynamic_picture
    group_id = str(event.group_id)
    if group_id not in __listens or len(__listens[group_id]) == 0:
        await bot.send(event=event, message="当前群组未设置动态监听。")
        return
    send_count = 0
    max_send_count = 3
    for uid in __listens[group_id]:
        if send_count >= max_send_count:
            break
        dynamics = await select_broadcast_dynamics(uid, max_count=1, last_broadcasted_ts=None)
        if len(dynamics) == 0:
            await bot.send(event=event, message=f"用户 {uid} 最近没有新的动态。")
        else:
            dynamic = dynamics[0]
            picture = await get_dynamic_picture(dynamic)
            msg = Message()
            msg += MessageSegment.text(f"用户 {uid} 有新的动态：\n")
            msg += MessageSegment.image(picture)
            send_count += 1
            await bot.send(event=event, message=msg)


require('nonebot_plugin_apscheduler')

from nonebot_plugin_apscheduler import scheduler


# 定时检查是否有新的动态, 并推送到对应群组
@scheduler.scheduled_job('cron', minute='5,35')
async def _():
    bots = nonebot.get_bots()
    # 没有挂载到任何主机时，跳过
    if not bots:
        return
    # 没有任何监听配置时，跳过
    if not __listens:
        return
    # 采集所有机器人所管理的群列表
    bot_groups = {}
    for bot in bots.values():
        group_list = await bot.get_group_list()
        bot_groups[bot.self_id] = {str(group['group_id']) for group in group_list}
    # 构造反向索引: 群号 -> 机器人实例列表
    group_bots = {}
    for bot in bots.values():
        for group_id in bot_groups[bot.self_id]:
            if group_id not in group_bots:
                group_bots[group_id] = []
            group_bots[group_id].append(bot)
    from .dynamic import select_broadcast_dynamics, get_dynamic_picture
    # 遍历监听配置，检查动态更新
    for group_id, uid_list in __listens.items():
        # 如果没有机器人管理该群，跳过
        if group_id not in group_bots:
            continue
        for uid in uid_list:
            dynamics = await select_broadcast_dynamics(uid, max_count=1, last_broadcasted_ts=None)
            if len(dynamics) == 0:
                continue
            dynamic = dynamics[0]
            picture = await get_dynamic_picture(dynamic)
            msg = Message()
            msg += MessageSegment.text(f"用户 {uid} 有新的动态：\n")
            msg += MessageSegment.image(picture)
            # 随机选择一个机器人发送消息
            import random
            bot = random.choice(group_bots[group_id])
            await bot.send_group_msg(group_id=int(group_id), message=msg)

