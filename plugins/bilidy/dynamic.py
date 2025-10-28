import asyncio
import io
from pathlib import Path
from typing import Optional

from bilibili_api import user

from plugins.bilidy.playw import get_context


def __get_pub_ts(dynamic: dict) -> Optional[int]:
    try:
        return dynamic['modules']['module_author']['pub_ts']
    except KeyError:
        return None


class DynamicDataException(Exception):
    pass


async def select_broadcast_dynamics(
        uid: int,
        max_count: int = 3,
        last_broadcasted_ts: Optional[int] = None
) -> list[dict]:
    if max_count <= 0:
        return []
    u = user.User(uid)
    try:
        page = await u.get_dynamics_new()
        selected_dynamics: list[dict] = []
        items = page['items']

        if len(items) == 0:
            return selected_dynamics

        if len(items) == 1:
            pub_ts = __get_pub_ts(items[0])
            if pub_ts is None:
                raise DynamicDataException(f'动态数据异常: 无法从 {items[0]["id_str"]} 获取发布时间戳pub_ts')
            if last_broadcasted_ts is None or pub_ts > last_broadcasted_ts:
                selected_dynamics.append(items[0])
                return selected_dynamics
        else:  # len(items) >= 2
            # 检查是否包含置顶消息
            ts1 = __get_pub_ts(items[0])
            ts2 = __get_pub_ts(items[1])
            if ts1 is None or ts2 is None:
                raise DynamicDataException(f'动态数据异常: 无法从 {items[0]["id_str"]} 获取发布时间戳pub_ts')
            if ts1 < ts2:
                # 包含置顶消息
                items = items[1:]  # 去掉置顶消息
                # 从正确的位置再插入置顶消息
                temp_index = -1
                for i, item in enumerate(items):
                    pub_ts = __get_pub_ts(item)
                    if pub_ts is None:
                        continue
                    if pub_ts < ts1:
                        temp_index = i
                        break
                if temp_index != -1:
                    items.insert(temp_index, page['items'][0])
        for item in items:
            pub_ts = __get_pub_ts(item)
            if pub_ts is None:
                raise DynamicDataException(f'动态数据异常: 无法从 {items[0]["id_str"]} 获取发布时间戳pub_ts')
            if last_broadcasted_ts is None or pub_ts > last_broadcasted_ts:
                print(f'\x1b[2;32m有新动态 {item["id_str"]}\x1b[0m')
                selected_dynamics.append(item)
                if len(selected_dynamics) >= max_count:
                    break
    except KeyError as e:
        raise e
    except DynamicDataException as e:
        raise e
    return selected_dynamics


async def get_dynamic_picture(dynamic: dict) -> Optional[io.BytesIO]:
    try:
        dynamic_id = dynamic['id_str']
        url = f'https://m.bilibili.com/opus/{dynamic_id}'
        browser = await get_context()
        page = await browser.new_page()
        await page.goto(url)
        await page.wait_for_load_state('networkidle')
        close_dialog = await page.query_selector('.dialog-close')
        if close_dialog:
            await close_dialog.click()
            await asyncio.sleep(1)
        await page.evaluate(
            Path(__file__)
            .parent
            .joinpath('inject_opus.js')
            .read_text(encoding='utf-8')
        )

        opus_modules = await page.query_selector('div.opus-modules')

        # 将html节点树输出检查
        # html = await page.inner_html('html')
        # with open(f'./debug_opus_{dynamic_id}.html', 'w', encoding='utf-8') as f:
        #     f.write(html)

        screenshot_bytes = await opus_modules.screenshot()
        await browser.close()
        return io.BytesIO(screenshot_bytes)
    except Exception as e:
        raise Exception(f'获取动态图片失败: {e}') from e


__all__ = [
    'select_broadcast_dynamics',
    'get_dynamic_picture',
]
