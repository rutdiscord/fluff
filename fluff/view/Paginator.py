import discord


class Paginator(discord.ui.View):
    """Base paginator view with jump/previous/next buttons.

    Subclasses implement build_embed(), which must set self.max_page, clamp self.index,
    and call self._update_buttons() before returning the embed for the current page."""
    def __init__(self, author_id: int, timeout: float = 300):
        super().__init__(timeout=timeout)
        self.author_id = author_id
        self.index = 0
        self.max_page = 0
        self.message: discord.Message | None = None

    async def build_embed(self) -> discord.Embed:
        raise NotImplementedError

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
        if self.message:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass

    def _update_buttons(self):
        """disables buttons if out of range of valid pages"""
        self.previous_page.disabled = self.index == 0
        self.next_page.disabled = self.index == self.max_page

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Ensures that only the user who invoked the command to create this embed can change the pages"""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("Only the user who invoked this command can change the pages.", ephemeral=True)
            return False

        return True

    @discord.ui.button(label="🔢", style=discord.ButtonStyle.primary)
    async def jump_to_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(PageSelectModal(self))

    @discord.ui.button(label="◀", style=discord.ButtonStyle.secondary)
    async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.index -= 1
        await interaction.response.edit_message(embed=await self.build_embed(), view=self)

    @discord.ui.button(label="▶", style=discord.ButtonStyle.secondary)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.index += 1
        await interaction.response.edit_message(embed=await self.build_embed(), view=self)


class PageSelectModal(discord.ui.Modal, title="Jump to Page"):
    """Page select modal that handles jumping to a specific page"""
    def __init__(self, paginator_view: Paginator):
        super().__init__()
        self.paginator_view = paginator_view

        self.page_input = discord.ui.TextInput(
            label=f"Page number (1-{paginator_view.max_page + 1})",
            placeholder="e.g. 3",
            required=True,
        )
        self.add_item(self.page_input)

    async def on_submit(self, interaction: discord.Interaction):
        raw = self.page_input.value.strip()
        if not raw.isdigit() or not (1 <= int(raw) <= self.paginator_view.max_page + 1):
            return await interaction.response.send_message(
                f"Enter a page number between 1 and {self.paginator_view.max_page + 1}.",
                ephemeral=True,
            )

        self.paginator_view.index = int(raw) - 1
        await interaction.response.edit_message(
            embed=await self.paginator_view.build_embed(), view=self.paginator_view
        )
