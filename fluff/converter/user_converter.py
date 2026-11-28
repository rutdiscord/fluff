import re
from typing import Iterable, TypeVar

import discord
from discord.ext import commands

# A user mention (<@123> or <@!123>) or a raw user ID
MENTION_OR_ID_PATTERN = re.compile(r"^(<@!?\d{15,20}>|\d{15,20})$")

UserT = TypeVar("UserT", discord.User, discord.Member)

def find_by_username(users: Iterable[UserT], argument: str) -> UserT | None:
    """Finds a user by their account username (user.name), ignoring case."""
    username = argument.removeprefix("@").lower()

    for user in users:
        if user.name.lower() == username:
            return user
    return None


"""Converter that resolves a user mention, user ID, or account username to a discord user"""
class MentionIDOrUsernameUser(commands.Converter):
    async def convert(self, ctx: commands.Context, argument: str) -> discord.User:
        if MENTION_OR_ID_PATTERN.match(argument):
            return await commands.UserConverter().convert(ctx, argument)

        user = find_by_username(ctx.bot.users, argument)
        if user is None:
            raise commands.UserNotFound(argument)
        return user


"""Converter that resolves a user mention, user ID, or account username to a member of the current server"""
class MentionIDOrUsernameMember(commands.Converter):
    async def convert(self, ctx: commands.Context, argument: str) -> discord.Member:
        if MENTION_OR_ID_PATTERN.match(argument):
            return await commands.MemberConverter().convert(ctx, argument)

        member = find_by_username(ctx.guild.members, argument) if ctx.guild else None
        if member is None:
            raise commands.MemberNotFound(argument)
        return member
