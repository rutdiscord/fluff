from typing import Awaitable, Callable

import discord

from view.Paginator import Paginator

ENTRIES_PER_PAGE = 20
class WhitelistTextPaginator(Paginator):
    """Paginator class responsible for handling all pagination duties for whitelist embed"""
    def __init__(
        self,
        page_fetcher: Callable[[int, int, int], Awaitable[list[tuple[int, str]]]],
        count_fetcher: Callable[[int], Awaitable[int]],
        target_user_id: int,
        title: str,
        author_id: int,
    ):
        super().__init__(author_id=author_id)
        self.page_fetcher = page_fetcher    # e.g. self.repo.get_whitelisted_users_page
        self.count_fetcher = count_fetcher  # e.g. self.repo.get_whitelisted_users_count
        self.target_user_id = target_user_id
        self.title = title
        self.total_count = 0

    async def build_embed(self) -> discord.Embed:
        """Builds the actual embed by fetching data from database"""
        self.total_count = await self.count_fetcher(self.target_user_id)
        self.max_page = max((self.total_count - 1) // ENTRIES_PER_PAGE, 0)
        self.index = min(self.index, self.max_page)  # clamp if data shrank

        start = self.index * ENTRIES_PER_PAGE
        page_entries = await self.page_fetcher(self.target_user_id, start, ENTRIES_PER_PAGE)

        lines = [
            f"**{i + 1}.** <@{user_id}> ({discord.utils.escape_markdown(username)})"
            for i, (user_id, username) in enumerate(page_entries, start=start)
        ]

        embed = discord.Embed(
            title=self.title,
            description="\n".join(lines) if lines else "No entries.",
            color=discord.Color.light_embed(),
        )
        embed.set_footer(text=f"Page {self.index + 1}/{self.max_page + 1} • {self.total_count} total")
        self._update_buttons()
        return embed
