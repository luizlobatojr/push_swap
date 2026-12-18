/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   split_args.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 08:01:42 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 11:57:17 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static int	count_words(const char *str)
{
	int	count;

	count = 0;
	while (*str)
	{
		while (*str == ' ' || (*str >= 9 && *str <= 13))
			str++;
		if (*str)
		{
			count++;
			while (*str && *str != ' '
				&& !(*str >= 9 && *str <= 13))
				str++;
		}
	}
	return (count);
}

static int	word_length(const char *str)
{
	int	len;

	len = 0;
	while (str[len] && str[len] != ' '
		&& !(str[len] >= 9 && str[len] <= 13))
		len++;
	return (len);
}

void	ft_free_tokens(char **tokens)
{
	int	i;

	if (!tokens)
		return ;
	i = 0;
	while (tokens[i])
	{
		free(tokens[i]);
		i++;
	}
	free(tokens);
}

static char	*copy_word(const char *str, int len)
{
	char	*word;
	int		i;

	word = malloc(sizeof(char) * (len + 1));
	if (!word)
		return (NULL);
	i = 0;
	while (i < len)
	{
		word[i] = str[i];
		i++;
	}
	word[i] = '\0';
	return (word);
}

char	**ft_split_args(const char *str)
{
	char	**tokens;
	int		count;
	int		i;
	int		len;

	if (!str)
		return (NULL);
	count = count_words(str);
	tokens = malloc(sizeof(char *) * (count + 1));
	if (!tokens)
		return (NULL);
	i = 0;
	while (*str && i < count)
	{
		while (*str == ' ' || (*str >= 9 && *str <= 13))
			str++;
		len = word_length(str);
		tokens[i] = copy_word(str, len);
		if (!tokens[i])
			return (ft_free_tokens(tokens), NULL);
		str += len;
		i++;
	}
	tokens[i] = NULL;
	return (tokens);
}
