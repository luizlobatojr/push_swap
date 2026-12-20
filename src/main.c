/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/09 13:55:55 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 19:36:18 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static void	run_strategy(t_stack *a, t_stack *b, t_strategy strategy)
{
	if (strategy == STRATEGY_SIMPLE)
		simple_sort(a, b);
	else if (strategy == STRATEGY_MEDIUM)
		medium_sort(a, b);
	else
		radix_sort(a, b);
}

int	main(int argc, char **argv)
{
	t_stack		a;
	t_stack		b;
	t_strategy	strategy;
	int			bench;

	ft_stack_init(&a);
	ft_stack_init(&b);
	if (argc == 1)
		return (0);
	if (!ft_parse_options(argc, argv, &strategy, &bench))
		return (write(2, "Error\n", 6), 1);
	if (!ft_parse_args(argc, argv, &a))
		return (1);
	ft_index_stack(&a);
	if (!ft_stack_is_sorted(&a))
		run_strategy(&a, &b, strategy);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	(void)bench;
	return (0);
}
