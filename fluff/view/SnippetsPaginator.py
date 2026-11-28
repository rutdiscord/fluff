from typing import Awaitable, Callable

import discord

from database.model.Snippet import Snippet
from view.Paginator import Paginator

SNIPPETS_PER_PAGE = 9
class SnippetsPaginator(Paginator):
    """Paginator class responsible for handling all pagination duties for the snippets list embed"""
    def __init__(
        self,
        page_fetcher: Callable[[int, int, int], Awaitable[list[Snippet]]],
        count_fetcher: Callable[[int], Awaitable[int]],
        server_id: int,
        embed_builder: Callable[[list[Snippet]], discord.Embed],
        author_id: int,
    ):
        super().__init__(author_id=author_id)
        self.page_fetcher = page_fetcher    # e.g. self.snippets_repo.get_snippets_page
        self.count_fetcher = count_fetcher  # e.g. self.snippets_repo.get_snippets_count
        self.server_id = server_id
        self.embed_builder = embed_builder
        self.total_count = 0

    async def build_embed(self) -> discord.Embed:
        """Builds the embed for the current page by fetching data from database"""
        self.total_count = await self.count_fetcher(self.server_id)
        self.max_page = max((self.total_count - 1) // SNIPPETS_PER_PAGE, 0)
        self.index = max(0, min(self.index, self.max_page))

        start = self.index * SNIPPETS_PER_PAGE
        page_snippets = await self.page_fetcher(self.server_id, start, SNIPPETS_PER_PAGE)

        embed = self.embed_builder(page_snippets)
        page_text = f"Page {self.index + 1}/{self.max_page + 1} • {self.total_count} total"
        footer = embed.footer
        embed.set_footer(
            text=f"{footer.text} • {page_text}" if footer.text else page_text,
            icon_url=footer.icon_url,
        )
        self._update_buttons()
        return embed
