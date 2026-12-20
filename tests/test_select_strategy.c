/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_select_strategy.c                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/20 19:50:31 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 19:58:20 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static int	test_case(double disorder, t_strategy expected)
{
	t_strategy	result;

	result = ft_select_adaptive(disorder);
	if (result != expected)
	{
		printf("FAIL: disorder %.2f\n", disorder);
		return (1);
	}
	printf("PASS: disorder %.2f\n", disorder);
	return (0);
}

int	main(void)
{
	int	errors;

	errors = 0;
	errors += test_case(0.0, STRATEGY_SIMPLE);
	errors += test_case(0.1999, STRATEGY_SIMPLE);
	errors += test_case(0.2, STRATEGY_MEDIUM);
	errors += test_case(0.4999, STRATEGY_MEDIUM);
	errors += test_case(0.5, STRATEGY_COMPLEX);
	errors += test_case(1.0, STRATEGY_COMPLEX);
	if (errors == 0)
		printf("\nAll strategy tests passed!\n");
	return (errors != 0);
}
