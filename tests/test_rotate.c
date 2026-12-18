/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_rotate.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 07:38:13 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 19:25:34 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static void	print_stack(char *name, t_stack *stack)
{
	t_node	*current;

	printf("%s: ", name);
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
	ft_stack_add_back(&a, ft_node_new(30));
	ft_stack_add_back(&b, ft_node_new(40));
	ft_stack_add_back(&b, ft_node_new(50));
	printf("Antes:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	rr(&a, &b);
	printf("\nDepois de rr:\n");
	print_stack("A", &a);
	print_stack("B", &b);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (0);
}
