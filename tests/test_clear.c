/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_clear.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:25:20 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 19:39:01 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

int	main(void)
{
	t_stack	a;
	t_node	*node;

	ft_stack_init(&a);
	node = ft_node_new(10);
	ft_stack_add_back(&a, node);
	node = ft_node_new(20);
	ft_stack_add_back(&a, node);
	node = ft_node_new(30);
	ft_stack_add_back(&a, node);
	printf("Antes de clear:\n");
	printf("TOP: %d\n", a.top->value);
	printf("SIZE: %d\n", a.size);
	ft_stack_clear(&a);
	printf("\nDepois de clear:\n");
	printf("TOP: %p\n", (void *)a.top);
	printf("SIZE: %d\n", a.size);
	return (0);
}
