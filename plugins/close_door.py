import asyncio

import nonebot
from nonebot import require
from nonebot.adapters.onebot.v11 import GroupMessageEvent, Bot
from nonebot.permission import SuperUser
from nonebot.plugin.on import on_message
from nonebot.rule import fullmatch

__driver = nonebot.get_driver()


async def __check_promission(bot: Bot, group_id: int, user_id: int) -> bool:
    self_info = await bot.get_group_member_info(
        group_id=group_id,
        user_id=user_id,
    )
    return self_info["role"] == "admin" or self_info["role"] == "owner"


@on_message(rule=fullmatch(('关门', '开门')), permission=SuperUser()).handle()
async def _(bot: Bot, event: GroupMessageEvent):
    message = event.get_message().extract_plain_text().strip()
    if message in ['关门', '开门']:
        has_permission = await __check_promission(bot, event.group_id, event.self_id)
        if not has_permission:
            await bot.send(event=event, message="抱歉，我没有权限执行该操作。")
            return
        if message == '关门':
            print('执行关门指令')
            await bot.set_group_whole_ban(group_id=event.group_id, enable=True)
            await bot.send(event=event, message="咚！群已关闭")
        elif message == '开门':
            print('执行开门指令')
            await bot.set_group_whole_ban(group_id=event.group_id, enable=False)
            await bot.send(event=event, message="砰！群已开放")


require('nonebot_plugin_apscheduler')

from nonebot_plugin_apscheduler import scheduler

enable_groups: list[str] = []
try:
    enable_groups = getattr(__driver.config, 'close_door')['enable_groups']
except AttributeError:
    pass


async def __set_all_group_ban(bot: Bot, enable: bool):
    group_list = await bot.get_group_list()
    for group in group_list:
        group_id = str(group['group_id'])
        if group_id in enable_groups:
            print(f'执行定时指令: {group_id}, enable={enable}')
            await bot.set_group_whole_ban(group_id=int(group_id), enable=enable)
            await asyncio.sleep(5)


@scheduler.scheduled_job("cron", hour=0, minute=0)
async def close_group_at_night():
    print('\x1b[32m执行定时关门任务\x1b[0m')
    bots = nonebot.get_bots()
    for bot in bots.values():
        await __set_all_group_ban(bot, enable=True)


@scheduler.scheduled_job("cron", hour=9, minute=0)
async def open_group_in_morning():
    print('\x1b[32m执行定时开门任务\x1b[0m')
    bots = nonebot.get_bots()
    for bot in bots.values():
        await __set_all_group_ban(bot, enable=False)
