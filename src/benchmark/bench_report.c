/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   bench_report.c                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/20 20:16:05 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:23:08 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static const char	*get_strategy_name(t_strategy strategy)
{
	if (strategy == STRATEGY_SIMPLE)
		return ("Simple");
	if (strategy == STRATEGY_MEDIUM)
		return ("Medium");
	return ("Complex");
}

static const char	*get_complexity(t_strategy strategy)
{
	if (strategy == STRATEGY_SIMPLE)
		return ("O(n^2)");
	if (strategy == STRATEGY_MEDIUM)
		return ("O(n*sqrt(n))");
	return ("O(n log n)");
}

static unsigned long long	get_total(t_bench *bench)
{
	return (bench->sa + bench->sb + bench->ss
		+ bench->pa + bench->pb + bench->ra
		+ bench->rb + bench->rr + bench->rra
		+ bench->rrb + bench->rrr);
}

void	ft_print_bench(t_bench *bench, double disorder,
		t_strategy strategy)
{
	if (!bench)
		return ;
	fprintf(stderr, "[bench] disorder: %.2f%%\n", disorder * 100);
	fprintf(stderr, "[bench] strategy: %s\n",
		get_strategy_name(strategy));
	fprintf(stderr, "[bench] complexity: %s\n",
		get_complexity(strategy));
	fprintf(stderr, "[bench] total_ops: %llu\n", get_total(bench));
	fprintf(stderr, "[bench] sa: %llu sb: %llu ss: %llu\n",
		bench->sa, bench->sb, bench->ss);
	fprintf(stderr, "[bench] pa: %llu pb: %llu\n",
		bench->pa, bench->pb);
	fprintf(stderr, "[bench] ra: %llu rb: %llu rr: %llu\n",
		bench->ra, bench->rb, bench->rr);
	fprintf(stderr, "[bench] rra: %llu rrb: %llu rrr: %llu\n",
		bench->rra, bench->rrb, bench->rrr);
}
