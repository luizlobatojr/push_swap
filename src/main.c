/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/09 13:55:55 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 23:35:03 by lubatist         ###   ########.fr       */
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

static void	execute_sort(t_stack *a, t_stack *b, t_strategy *strategy)
{
	double	disorder;

	ft_index_stack(a);
	disorder = ft_compute_disorder(a);
	if (*strategy == STRATEGY_ADAPTIVE)
		*strategy = ft_select_adaptive(a->size, disorder);
	if (!ft_stack_is_sorted(a))
		run_strategy(a, b, *strategy);
	if (a->bench)
		ft_print_bench(a->bench, disorder, *strategy);
}

int	main(int argc, char **argv)
{
	t_stack		a;
	t_stack		b;
	t_strategy	strategy;
	int			bench;
	t_bench		bench_data;

	ft_stack_init(&a);
	ft_stack_init(&b);
	bench_data = (t_bench){0};
	if (argc == 1)
		return (0);
	if (!ft_parse_options(argc, argv, &strategy, &bench))
		return (write(2, "Error\n", 6), 1);
	if (bench)
	{
		a.bench = &bench_data;
		b.bench = &bench_data;
	}
	if (!ft_parse_args(argc, argv, &a))
		return (1);
	execute_sort(&a, &b, &strategy);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (0);
}
