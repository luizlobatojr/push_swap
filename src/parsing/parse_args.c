/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parse_args.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 13:00:39 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 19:31:04 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static int	process_token(const char *token, t_stack *stack)
{
	t_node	*node;
	int		value;

	if (!ft_parse_number(token, &value))
		return (0);
	node = ft_node_new(value);
	if (!node)
		return (0);
	ft_stack_add_back(stack, node);
	return (1);
}

static int	process_argument(const char *arg, t_stack *stack)
{
	char	**tokens;
	int		i;

	tokens = ft_split_args(arg);
	if (!tokens || !tokens[0])
	{
		ft_free_tokens(tokens);
		return (0);
	}
	i = 0;
	while (tokens[i])
	{
		if (!process_token(tokens[i], stack))
		{
			ft_free_tokens(tokens);
			return (0);
		}
		i++;
	}
	ft_free_tokens(tokens);
	return (1);
}

static int	parse_error(t_stack *stack)
{
	ft_stack_clear(stack);
	write(2, "Error\n", 6);
	return (0);
}

int	ft_parse_args(int argc, char **argv, t_stack *stack)
{
	int	i;

	if (!stack || !argv || argc < 1)
		return (0);
	i = 1;
	while (i < argc)
	{
		if (!ft_is_option(argv[i]))
		{
			if (!process_argument(argv[i], stack))
				return (parse_error(stack));
		}
		i++;
	}
	if (!ft_check_duplicates(stack))
		return (parse_error(stack));
	return (1);
}
