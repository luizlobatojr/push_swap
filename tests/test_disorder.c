/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_disorder.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/20 19:51:13 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 19:57:45 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

/*#include "push_swap.h"
#include <stdio.h>

static void	add_index(t_stack *stack, int index)
{
	t_node *node;

	node = ft_node_new(index);
	if (!node)
		return;
	node->index = index;
	ft_stack_add_back(stack, node);
}

static int	check_disorder(int *values, int size, double expected)
{
	t_stack	stack;
	double	result;
	int		i;

	ft_stack_init(&stack);
	i = 0;
	while (i < size)
	{
		add_index(&stack, values[i]);
		i++;
	}
	result = ft_compute_disorder(&stack);
	ft_stack_clear(&stack);
	if (result < expected - 0.0001 || result > expected + 0.0001)
	{
		printf("FAIL: expected %.4f, got %.4f\n",
			   expected, result);
		return (1);
	}
	printf("PASS: disorder %.4f\n", result);
	return (0);
}

int	main(void)
{
	int	errors;
	int	sorted[5];
	int	partial[5];
	int	reverse[5];
	int	mixed[5];

	sorted[0] = 0;
	sorted[1] = 1;
	sorted[2] = 2;
	sorted[3] = 3;
	sorted[4] = 4;

	partial[0] = 0;
	partial[1] = 1;
	partial[2] = 3;
	partial[3] = 2;
	partial[4] = 4;

	reverse[0] = 4;
	reverse[1] = 3;
	reverse[2] = 2;
	reverse[3] = 1;
	reverse[4] = 0;

	mixed[0] = 2;
	mixed[1] = 0;
	mixed[2] = 1;
	mixed[3] = 3;
	mixed[4] = 4;

	errors = 0;
	errors += check_disorder(sorted, 5, 0.0);
	errors += check_disorder(partial, 5, 0.1);
	errors += check_disorder(reverse, 5, 1.0);
	errors += check_disorder(mixed, 5, 0.2);
	if (errors == 0)
		printf("\nAll disorder tests passed!\n");
	return (errors != 0);
}*/
