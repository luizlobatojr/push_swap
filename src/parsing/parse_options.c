/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parse_options.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/20 19:18:21 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 19:31:46 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static int	str_equal(const char *s1, const char *s2)
{
	while (*s1 && *s1 == *s2)
	{
		s1++;
		s2++;
	}
	return (*s1 == *s2);
}

static int	set_strategy(char *arg, t_strategy *strategy)
{
	if (str_equal(arg, "--simple"))
		*strategy = STRATEGY_SIMPLE;
	else if (str_equal(arg, "--medium"))
		*strategy = STRATEGY_MEDIUM;
	else if (str_equal(arg, "--complex"))
		*strategy = STRATEGY_COMPLEX;
	else if (str_equal(arg, "--adaptive"))
		*strategy = STRATEGY_ADAPTIVE;
	else
		return (0);
	return (1);
}

int	ft_is_option(const char *arg)
{
	if (str_equal(arg, "--simple") || str_equal(arg, "--medium"))
		return (1);
	if (str_equal(arg, "--complex") || str_equal(arg, "--adaptive"))
		return (1);
	if (str_equal(arg, "--bench"))
		return (1);
	return (0);
}

int	ft_parse_options(int argc, char **argv,
		t_strategy *strategy, int *bench)
{
	int	i;
	int	strategy_count;
	int	bench_count;

	if (!argv || !strategy || !bench || argc < 1)
		return (0);
	*strategy = STRATEGY_ADAPTIVE;
	*bench = 0;
	i = 1;
	strategy_count = 0;
	bench_count = 0;
	while (i < argc)
	{
		if (set_strategy(argv[i], strategy))
			strategy_count++;
		else if (str_equal(argv[i], "--bench"))
		{
			bench_count++;
			*bench = 1;
		}
		if (strategy_count > 1 || bench_count > 1)
			return (0);
		i++;
	}
	return (1);
}
