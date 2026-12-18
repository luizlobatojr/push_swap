/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_ops.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:56:55 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 19:36:13 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static void	print_stack(t_stack *stack)
{
	t_node	*current;

	current = stack->top;
	while (current)
	{
		printf("%d ", current->value);
		current = current->next;
	}
	printf("\n");
}

int	main(void)
{
	t_stack	a;
	t_stack	b;

	ft_stack_init(&a);
	ft_stack_init(&b);
	ft_stack_add_back(&a, ft_node_new(10));
	ft_stack_add_back(&a, ft_node_new(20));
	ft_stack_add_back(&b, ft_node_new(30));
	ft_stack_add_back(&b, ft_node_new(40));
	printf("Antes:\n");
	print_stack(&a);
	print_stack(&b);
	ss(&a, &b);
	printf("Depois:\n");
	print_stack(&a);
	print_stack(&b);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (0);
}
